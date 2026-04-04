from urllib import request
from django.shortcuts import render, redirect
from .models import Item, Order
from .form import ItemForm
from django.contrib.auth.decorators import login_required
from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy 
from django.core.paginator import Paginator
from django.views.decorators.cache import cache_page 
from django.views.decorators.vary import vary_on_headers
import logging
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .serializers import ItemSerializer, OrderSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from .permissions import IsOwnerOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


#importing for API
from django.http import JsonResponse
# Create your views here.

logger = logging.getLogger(__name__)

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsOwnerOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    # filterset_fields = ["item_name", "item_price"]
    # ordering_fields = ["item_name", "item_price"]
    search_fields = ['item_name', 'item_description']
    throttle_classes=[AnonRateThrottle, UserRateThrottle]

    # def perform_create(self, serializer):
    #     serializer.save(user_name=self.request.user)

# class ItemViewSet(viewsets.ModelViewSet):
#     queryset = Item.objects.all()
#     serializer_class = ItemSerializer


class ItemListCreateAPI(generics.ListCreateAPIView):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer


class ItemRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer

# class ItemListAPIView(APIView):
#     def get(self, request):
#         items = Item.objects.all()
#         serializer = ItemSerializer(items, many=True)
#         return Response(serializer.data)
#     def post(self, request):
#         serializer = ItemSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
        
class ItemDetailAPIView(APIView):
    def get_object(self, pk):
        try:
            return Item.objects.get(pk=pk)
        
        except Item.DoesNotExist:
            return None
        
    def get(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({"Error:":"Item not found"})
        serializer = ItemSerializer(item)
        return Response(serializer.data)
    
    def put(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({"ERROR":"Item not found"})
        serializer = ItemSerializer(item, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
    def delete(self, request, pk):
        item = self.get_object(pk)
        if not item:
            return Response({"ERROR":"Item not found"})
        item.delete()
        return Response({"Message":"Item was deleted"})


# @api_view(['GET','POST'])
# def item_list_api(request):
#     if request.method == 'GET':
#         items = Item.objects.all()
#         serializer = ItemSerializer(items,many=True)
#         return Response(serializer.data)
#     elif request.method == 'POST':
#         serializer = ItemSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)

# @api_view(['GET','PUT','DELETE'])
# def item_details_api(request, pk):
#         items = Item.objects.get(pk = pk)
#         if request.method == 'GET':
#             serializer = ItemSerializer(items)
#             return Response(serializer.data)
#         elif request.method == 'PUT':
#             serializer = ItemSerializer(items, data=request.data)
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data)
#         elif request.method == 'DELETE':
#             items.delete()
#             return Response({'message':'This item deleted'})


# @login_required
# @cache_page(60 * 15)
# @vary_on_headers("User-Agent")
def index(request):
    logger.info("Fetching all items from the database.")
    logger.info(f"User [{timezone.now().isoformat()}] {request.user} requested item list from {request.META.get('REMOTE_ADDR')}")
    item_list = Item.objects.all() 
    logger.debug(f"Found {item_list.count()} items")
    paginator = Paginator(item_list, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, 'myapp/index.html', {'page_obj': page_obj})

class IndexClassView(ListView):
    model = Item
    template_name = 'myapp/index.html'
    context_object_name = 'item_list'

def details(request, id):
    logger.info(f"Fetching an item with id: {id}")
    try:
        item = get_object_or_404(Item,pk=id)
        item = Item.objects.get(id=id)
        logger.debug(f"Item found {item.item_name} {item.item_price}")
    except Exception as e:
        logger.error(f"Error fetching the item %s: %s",id,e)
        raise
    return render(request, 'myapp/detail.html', {'item': item})

# class FoodDetail(DetailView):
#     model = Item
#     template_name = 'myapp/detail.html'
#     context_object_name = 'item'

def create_item(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST":
        form = ItemForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('myapp:index')
        
    form = ItemForm()
    return render(request, 'myapp/item-form.html', {'form': form})

class ItemCreateView(CreateView):
    model = Item
    fields = ['item_name', 'item_description', 'item_price', 'item_image']

    def form_valid(self, form):
        form.instance.user_name =  self.request.user
        return super().form_valid(form)

def update_item(request, id):
    item = Item.objects.get(id=id)
    form = ItemForm(request.POST or None, instance=item)
    if form.is_valid():
        form.save()
        return redirect('myapp:index')
    return render(request, 'myapp/item-form.html' , {'form': form}) 

class ItemUpdateView(UpdateView):
    model = Item
    fields = ['item_name', 'item_description', 'item_price', 'item_image']
    template_name_suffix = '_update_form'

    def get_queryset(self):
        return Item.objects.filter(user_name = self.request.user)

def delete_item(request, id):
    item = Item.objects.get(id=id)
    if request.method == "POST":
        item.delete()
        return redirect('myapp:index')
    
    return render(request, 'myapp/item-delete.html')

class ItemDeleteView(DeleteView):
    model = Item
    # template_name_suffix = '_confirm_delete'
    success_url = reverse_lazy('myapp:index')

def get_objects(request):
    for item in Item.objects.all():
        print(item.item_name)

def get_objects_optimized(request):
    items = Item.objects.only('item_name')
    for item in items:
        print(item.item_name)