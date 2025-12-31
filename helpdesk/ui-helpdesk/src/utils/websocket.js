import { io } from 'socket.io-client';
import { addNotification } from '../store/slices/notificationSlice';

let socket = null;

export const connectWebSocket = (token, dispatch) => {
  const WS_URL = import.meta.env.VITE_WS_URL || 'http://localhost:8000';

  socket = io(WS_URL, {
    auth: { token },
    transports: ['websocket'],
    path: '/api/notifications/ws',
  });

  socket.on('connect', () => {
    console.log('WebSocket connected');
  });

  socket.on('notification', (notification) => {
    console.log('Received notification:', notification);
    dispatch(addNotification(notification));
    
    // Show browser notification if permitted
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification(notification.title, {
        body: notification.message,
        icon: '/favicon.ico',
      });
    }
  });

  socket.on('disconnect', () => {
    console.log('WebSocket disconnected');
  });

  socket.on('connect_error', (error) => {
    console.error('WebSocket connection error:', error);
  });

  // Request notification permission
  if ('Notification' in window && Notification.permission === 'default') {
    Notification.requestPermission();
  }
};

export const disconnectWebSocket = () => {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
};

export const getSocket = () => socket;
