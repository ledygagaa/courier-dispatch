from rest_framework import viewsets, status, serializers  # Добавили serializers
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, Courier, Client, Order, OrderStatusHistory
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    CourierSerializer,
    ClientSerializer,
    OrderSerializer,
    OrderCreateSerializer,
    OrderStatusHistorySerializer
)
class LoginView(APIView):
    permission_classes = (AllowAny,)
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({'error': 'Заполните все поля'}, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=username, password=password)
        
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
        return Response({'error': 'Неверный логин или пароль'}, status=status.HTTP_401_UNAUTHORIZED)

class RegistrationViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        if user.role == 'courier':
            Courier.objects.create(user=user)
        elif user.role == 'client':
            Client.objects.create(user=user)
            
        return Response({
            'user': UserSerializer(user).data,
            'message': 'Регистрация успешна'
        }, status=status.HTTP_201_CREATED)

class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'dispatcher']:
            return Order.objects.all()
        elif user.role == 'courier':
            try:
                courier = user.courier_profile
                return Order.objects.filter(courier=courier) | Order.objects.filter(status='pending')
            except:
                return Order.objects.filter(status='pending')
        elif user.role == 'client':
            try:
                client = user.client_profile
                return Order.objects.filter(client=client)
            except:
                return Order.objects.none()
        return Order.objects.none()

    def perform_create(self, serializer):
        if self.request.user.role not in ['client', 'admin', 'dispatcher']:
            raise serializers.ValidationError("Только клиенты могут создавать заказы")
        
        try:
            client = self.request.user.client_profile
        except:
            client = Client.objects.create(user=self.request.user)
            
        order = serializer.save(client=client)
        
        OrderStatusHistory.objects.create(
            order=order,
            old_status=None,
            new_status=order.status,
            changed_by=self.request.user
        )

    @action(detail=True, methods=['post'])
    def take_order(self, request, pk=None):
        order = self.get_object()
        user = request.user
        
        if user.role != 'courier':
            return Response({'error': 'Только курьеры могут брать заказы'}, status=status.HTTP_403_FORBIDDEN)
        
        if order.status != 'pending':
            return Response({'error': 'Заказ уже не доступен'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            courier = user.courier_profile
        except:
            return Response({'error': 'Профиль курьера не найден'}, status=status.HTTP_400_BAD_REQUEST)
            
        old_status = order.status
        order.courier = courier
        order.status = 'assigned'
        order.save()
        
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status=order.status,
            changed_by=user
        )
        
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        user = request.user
        
        if user.role != 'courier':
            return Response({'error': 'Только курьеры могут менять статус'}, status=status.HTTP_403_FORBIDDEN)
        
        if order.courier != user.courier_profile:
            return Response({'error': 'Вы не назначены на этот заказ'}, status=status.HTTP_403_FORBIDDEN)
            
        new_status = request.data.get('status')
        valid_statuses = ['picked_up', 'in_transit', 'delivered']
        
        if new_status not in valid_statuses:
            return Response({'error': 'Неверный статус'}, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = order.status
        order.status = new_status
        
        if new_status == 'delivered':
            order.completed_at = timezone.now()
            order.courier.total_deliveries += 1
            order.courier.save()
        
        order.save()
        
        OrderStatusHistory.objects.create(
            order=order,
            old_status=old_status,
            new_status=new_status,
            changed_by=user
        )
        
        return Response(OrderSerializer(order).data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        queryset = self.get_queryset()
        return Response({
            'total': queryset.count(),
            'pending': queryset.filter(status='pending').count(),
            'assigned': queryset.filter(status='assigned').count(),
            'in_transit': queryset.filter(status='in_transit').count(),
            'delivered': queryset.filter(status='delivered').count(),
            'cancelled': queryset.filter(status='cancelled').count(),
        })

class CourierViewSet(viewsets.ModelViewSet):
    queryset = Courier.objects.all()
    serializer_class = CourierSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def available(self, request):
        couriers = Courier.objects.filter(is_available=True)
        return Response(CourierSerializer(couriers, many=True).data)

class OrderStatusHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OrderStatusHistory.objects.all()
    serializer_class = OrderStatusHistorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        order_id = self.request.query_params.get('order_id')
        if order_id:
            return OrderStatusHistory.objects.filter(order_id=order_id)
        return OrderStatusHistory.objects.all()