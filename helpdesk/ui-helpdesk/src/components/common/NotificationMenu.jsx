import React, { useEffect } from 'react';
import {
  Menu,
  MenuItem,
  Typography,
  Box,
  Divider,
  Button,
  List,
  ListItem,
  ListItemText,
  IconButton,
} from '@mui/material';
import { Close, CheckCircle } from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import {
  fetchNotifications,
  markAsRead,
  markAllAsRead,
} from '../../store/slices/notificationSlice';
import { formatDistanceToNow } from 'date-fns';

const NotificationMenu = ({ anchorEl, open, onClose }) => {
  const dispatch = useDispatch();
  const { list } = useSelector((state) => state.notifications);

  useEffect(() => {
    if (open) {
      dispatch(fetchNotifications());
    }
  }, [open, dispatch]);

  const handleMarkAsRead = (notificationId, event) => {
    event.stopPropagation();
    dispatch(markAsRead(notificationId));
  };

  const handleMarkAllAsRead = () => {
    dispatch(markAllAsRead());
  };

  return (
    <Menu
      anchorEl={anchorEl}
      open={open}
      onClose={onClose}
      PaperProps={{
        style: {
          maxHeight: 400,
          width: 360,
        },
      }}
    >
      <Box sx={{ p: 2, display: 'flex', justifyContent: 'space-between' }}>
        <Typography variant="h6">Notifications</Typography>
        <Button size="small" onClick={handleMarkAllAsRead}>
          Mark all read
        </Button>
      </Box>
      <Divider />

      {list.length === 0 ? (
        <Box sx={{ p: 3, textAlign: 'center' }}>
          <Typography color="text.secondary">No notifications</Typography>
        </Box>
      ) : (
        <List sx={{ p: 0 }}>
          {list.map((notification) => (
            <ListItem
              key={notification.notification_id}
              sx={{
                bgcolor: notification.is_read ? 'transparent' : 'action.hover',
                borderBottom: 1,
                borderColor: 'divider',
              }}
            >
              <ListItemText
                primary={notification.title}
                secondary={
                  <>
                    <Typography variant="body2" color="text.secondary">
                      {notification.message}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {formatDistanceToNow(new Date(notification.created_at), {
                        addSuffix: true,
                      })}
                    </Typography>
                  </>
                }
              />
              {!notification.is_read && (
                <IconButton
                  size="small"
                  onClick={(e) =>
                    handleMarkAsRead(notification.notification_id, e)
                  }
                >
                  <CheckCircle color="primary" />
                </IconButton>
              )}
            </ListItem>
          ))}
        </List>
      )}
    </Menu>
  );
};

export default NotificationMenu;
