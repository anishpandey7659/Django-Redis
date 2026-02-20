from django.shortcuts import render
from rest_framework import viewsets, status
from .models import Product
from .serializer import ProductSerializer
from django.core.cache import cache
from rest_framework.decorators import action
from rest_framework.response import Response
from .rate_limiter import rate_limit
# Create your views here.

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    # ✅ Cache product list
    @rate_limit(max_requests=5, time_window=60)  # Limit to 100 requests per minute
    def list(self, request):
        cache_key = "product_list"
        cached_data = cache.get(cache_key)

        if cached_data:
            print("✅ Serving from CACHE")
            return Response(cached_data)

        queryset = Product.objects.all()
        serializer = ProductSerializer(queryset, many=True)
        cache.set(cache_key, serializer.data, timeout=60*5)  # cache for 5 minutes
        print("🔄 Serving from DATABASE")
        return Response(serializer.data)

    # ✅ Cache single product
    def retrieve(self, request, pk=None):
        cache_key = f"product_{pk}"
        cached_data = cache.get(cache_key)

        if cached_data:
            print(f"✅ Serving product {pk} from CACHE")
            return Response(cached_data)

        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductSerializer(product)
        cache.set(cache_key, serializer.data, timeout=60*5)
        return Response(serializer.data)

    # ✅ Clear cache when product is created
    def create(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            cache.delete("product_list")  # clear list cache
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # ✅ Clear cache when product is updated
    def update(self, request, pk=None):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            cache.delete("product_list")
            cache.delete(f"product_{pk}")
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # ✅ Clear cache when product is deleted
    def destroy(self, request, pk=None):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        product.delete()
        cache.delete("product_list")
        cache.delete(f"product_{pk}")
        return Response({"message": "Product deleted"}, status=status.HTTP_204_NO_CONTENT)

    # ✅ Extra: Search by name
    @action(detail=False, methods=['get'], url_path='search')
    def search(self, request):
        query = request.query_params.get('name', '')
        if not query:
            return Response({"error": "Provide ?name= query"}, status=status.HTTP_400_BAD_REQUEST)

        cache_key = f"search_{query}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        products = Product.objects.filter(name__icontains=query)
        serializer = ProductSerializer(products, many=True)
        cache.set(cache_key, serializer.data, timeout=60*2)
        return Response(serializer.data)

    # ✅ Extra: Get products with low stock
    @action(detail=False, methods=['get'], url_path='low-stock')
    def low_stock(self, request):
        cache_key = "low_stock_products"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        products = Product.objects.filter(stock__lte=10)
        serializer = ProductSerializer(products, many=True)
        cache.set(cache_key, serializer.data, timeout=60*3)
        return Response(serializer.data)

    # ✅ Extra: Get expensive products (price > 500)
    @action(detail=False, methods=['get'], url_path='expensive')
    def expensive(self, request):
        cache_key = "expensive_products"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        products = Product.objects.filter(price__gte=500)
        serializer = ProductSerializer(products, many=True)
        cache.set(cache_key, serializer.data, timeout=60*5)
        return Response(serializer.data)

    # ✅ Extra: Clear all cache manually
    @action(detail=False, methods=['post'], url_path='clear-cache')
    def clear_cache(self, request):
        cache.clear()
        return Response({"message": "✅ All cache cleared"})
    
import redis
r=redis.Redis()

class PublishNotification(viewsets.ViewSet):
    def create(self, request):
        message = request.data.get('message', 'No message provided')
        r.publish('notifications', message)
        return Response({"message": f"Notification Send"})
    
class LeaderBoardAPI(viewsets.ViewSet):
    def create(self, request):
        user_id = request.data.get('user_id')
        score = request.data.get('score')


        if not user_id or score is None:
            return Response({"error": "user_id and score are required"}, status=status.HTTP_400_BAD_REQUEST)
        r.zadd('leaderboard', {user_id: score})
        return Response({"message": f"Score of {score} for user {user_id} added to leaderboard"})

    def list(self, request):
        top_users = r.zrevrange('leaderboard', 0, 9, withscores=True)
        leaderboard = [{"user_id": user_id.decode('utf-8'), "score": score} for user_id, score in top_users]
        return Response(leaderboard)

        
        