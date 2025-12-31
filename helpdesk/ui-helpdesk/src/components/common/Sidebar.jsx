import React from 'react';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Divider,
} from '@mui/material';
import {
  Dashboard,
  ConfirmationNumber,
  ShoppingCart,
  Book,
  ChangeCircle,
  BugReport,
  BarChart,
  AdminPanelSettings, // Add this
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import { useSelector } from 'react-redux';

const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { sidebarOpen } = useSelector((state) => state.ui);
  const { user } = useSelector((state) => state.auth);

  const menuItems = [
    { text: 'Dashboard', icon: <Dashboard />, path: '/dashboard' },
    { text: 'Tickets', icon: <ConfirmationNumber />, path: '/tickets' },
    {
      text: 'Service Catalog',
      icon: <ShoppingCart />,
      path: '/catalog',
    },
    {
      text: 'Knowledge Base',
      icon: <Book />,
      path: '/knowledge-base',
    },
    {
      text: 'Changes',
      icon: <ChangeCircle />,
      path: '/changes',
      roles: ['admin', 'manager', 'technician'],
    },
    {
      text: 'Problems',
      icon: <BugReport />,
      path: '/problems',
      roles: ['admin', 'manager', 'technician'],
    },
    {
      text: 'Analytics',
      icon: <BarChart />,
      path: '/analytics',
      roles: ['admin', 'manager'],
    },
  ];

  const adminItems = [
    {
      text: 'Admin Panel',
      icon: <AdminPanelSettings />,
      path: '/admin',
      roles: ['admin'],
    },
  ];

  const filteredItems = menuItems.filter(
    (item) => !item.roles || item.roles.includes(user?.role)
  );

  const filteredAdminItems = adminItems.filter(
    (item) => !item.roles || item.roles.includes(user?.role)
  );

  return (
    <Drawer
      variant="persistent"
      open={sidebarOpen}
      sx={{
        width: 240,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: 240,
          boxSizing: 'border-box',
        },
      }}
    >
      <Toolbar />
      <Divider />
      <List>
        {filteredItems.map((item) => (
          <ListItem key={item.text} disablePadding>
            <ListItemButton
              selected={location.pathname === item.path}
              onClick={() => navigate(item.path)}
            >
              <ListItemIcon>{item.icon}</ListItemIcon>
              <ListItemText primary={item.text} />
            </ListItemButton>
          </ListItem>
        ))}
      </List>
      
      {filteredAdminItems.length > 0 && (
        <>
          <Divider />
          <List>
            {filteredAdminItems.map((item) => (
              <ListItem key={item.text} disablePadding>
                <ListItemButton
                  selected={location.pathname === item.path}
                  onClick={() => navigate(item.path)}
                  sx={{
                    bgcolor: 'error.main',
                    color: 'white',
                    '&:hover': {
                      bgcolor: 'error.dark',
                    },
                    '&.Mui-selected': {
                      bgcolor: 'error.dark',
                      '&:hover': {
                        bgcolor: 'error.dark',
                      },
                    },
                  }}
                >
                  <ListItemIcon sx={{ color: 'white' }}>{item.icon}</ListItemIcon>
                  <ListItemText primary={item.text} />
                </ListItemButton>
              </ListItem>
            ))}
          </List>
        </>
      )}
    </Drawer>
  );
};

export default Sidebar;