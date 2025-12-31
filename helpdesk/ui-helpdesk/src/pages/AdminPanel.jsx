import React, { useState } from 'react';
import { Box, Tabs, Tab, Paper, Typography } from '@mui/material';
import { useSelector } from 'react-redux';
import { Navigate } from 'react-router-dom';
import CategoryManagement from '../components/admin/CategoryManagement';
import UserManagement from '../components/admin/UserManagement';
import SystemSettings from '../components/admin/SystemSettings';

const AdminPanelPage = () => {
  const { user } = useSelector((state) => state.auth);
  const [tabValue, setTabValue] = useState(0);

  // Check if user is admin
  if (!user || user.role !== 'admin') {
    return <Navigate to="/dashboard" />;
  }

  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3 }}>
        Admin Panel
      </Typography>

      <Paper sx={{ mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="Categories" />
          <Tab label="Users" />
          <Tab label="System Settings" />
        </Tabs>
      </Paper>

      {tabValue === 0 && <CategoryManagement />}
      {tabValue === 1 && <UserManagement />}
      {tabValue === 2 && <SystemSettings />}
    </Box>
  );
};

export default AdminPanelPage;