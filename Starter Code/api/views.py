from django.db.models import Max, Min
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status, viewsets
from rest_framework.decorators import api_view
from rest_framework.pagination import (LimitOffsetPagination,
                                       PageNumberPagination)
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from api.filters import InStockFilterBackend, OrderFilter, ProductFilter
from api.models import Order, OrderItem, Product
from api.serializers import (OrderItemSerializer, OrderSerializer,
                             ProductInfoSerializer, ProductSerializer,OrderCreateSerializer)


class ProductCreateListView(generics.ListCreateAPIView):
    queryset=Product.objects.order_by('pk')
    serializer_class= ProductSerializer
    filterset_class = ProductFilter
    filter_backends = [DjangoFilterBackend,filters.SearchFilter,filters.OrderingFilter,InStockFilterBackend]
    search_fields = ['name','description']
    ordering_fields =['name','price','stock']
    pagination_class =LimitOffsetPagination
    #pagination_class.page_size = 3
    #pagination_class.page_query_param ='pagenum'
    #pagination_class.page_size_query_param = 'size'
    #pagination_class.max_page_size =4

    def get_permissions(self):

        self.permission_classes = [AllowAny]
        if self.request.method == "POST":
            self.permission_classes = [IsAdminUser]
        return super().get_permissions()

#class ProductCreatAPIView(generics.CreateAPIView):
#    model = Product
#    serializer_class=ProductSerializer

    def create(self,request,*args,**kwargs):
        print(request.data)
        return super().create(request,*args,**kwargs)
    

#@api_view(['GET'])
#def Product_list(request):
#    product=Product.objects.all()
 #   serializer=ProductSerializer(product,many=True)
  #  return Response(serializer.data)

#@api_view(['GET'])
#def product_detail(request,pk):
#    product=get_object_or_404(Product,pk=pk)
#    serializer=ProductSerializer(product)
#    return Response(serializer.data)

class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer
    lookup_url_kwarg='product_id'

    def get_permissions(self):
        self.permission_classes = [AllowAny]
        if self.request.method in ['PATCH','PUT','DELETE']:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()

#class OrderListAPIView(generics.ListAPIView):
#   queryset=Order.objects.prefetch_related('items__product')
 #   serializer_class = OrderSerializer

#class UserOrderListAPIView(generics.ListAPIView):
 #   queryset=Order.objects.prefetch_related('items__product')
  #  serializer_class = OrderSerializer
   # permission_classes = [IsAuthenticated]

    #def get_queryset(self):
     #   qs=super().get_queryset()
      #  return qs.filter(user=self.request.user)

#@api_view(['GET'])
#def Order_list(request):
#    orders=Order.objects.prefetch_related('items','items__product').all()
#    serializer=OrderSerializer(orders,many=True)
#   return Response(serializer.data)

class OrderViewsets(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = OrderFilter
    filter_backends = [DjangoFilterBackend]

    def perform_create(self,serializer):
        serializer.save(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        qs= super().get_queryset()
        if not self.request.user.is_staff:
            qs=qs.filter(user=self.request.user)
        return qs

    @action(detail=False,methods=['get'],url_path='user-orders',permission_classes = [IsAuthenticated])
    def user_details(self,request):
        orders = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(orders,many=True)
        return Response(serializer.data)
    
class ProductinfoAPIView(APIView):
    def get(self,request):
        products=Product.objects.all('items__product')
        serializer=ProductInfoSerializer({
            'products':products,
            'count' : len(products),
            'max_price': products.aggregate(max_price=Max('price'))['max_price']

        })
        return Response(serializer.data)

#@api_view(['GET'])
#def Product_info(request):
#    products=Product.objects.all()
#    serializer=ProductInfoSerializer({
#        'products': products,
#        'count': len(products),
#        'max_price': products.aggregate(max_price=Min('price'))['max_price']

 #   })
 #   return Response(serializer.data)


