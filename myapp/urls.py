from django.urls import path, include
from . import views
from django.views.decorators.cache import cache_page 
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

app_name = 'myapp'

router = DefaultRouter()
router.register(r'items',views.ItemViewSet, basename='item')
router.register(r'orders',views.OrderViewSet, basename='order')


urlpatterns = [    

    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair_view'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('api/',include(router.urls)),

    #URL patterns of API with DRF
    # path("api/items/", views.ItemListCreateAPI.as_view(), name="item_list_api"),
    # path('api/items/<int:pk>/', views.ItemRetrieveUpdateDestroyAPIView.as_view(), name='item_details_api'),
    #URL patterns of djangoapp
    path('',cache_page(60 * 15) (views.index), name='index'),
    path('<int:id>/', views.details, name='details'),
    path('add/', views.create_item, name='create_item'),
    path('update/<int:pk>/', views.ItemUpdateView.as_view(), name='update_item'),
    path('delete/<int:id>/', views.delete_item, name='delete_item'),
]
