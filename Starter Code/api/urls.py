from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

urlpatterns = [
    path('product/',views.ProductCreateListView.as_view()),
    #path('product/create/',views.ProductCreatAPIView.as_view()),
    path('product/<int:product_id>/',views.ProductDetailView.as_view()),
    #path('orders/',views.OrderListAPIView.as_view()),
    path('product/info/',views.ProductinfoAPIView.as_view()),
    #path('user-orders/',views.UserOrderListAPIView.as_view(),name='user-orders'),
]

router = DefaultRouter()
router.register('order',views.OrderViewsets)
urlpatterns += router.urls
