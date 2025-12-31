import React from 'react';
import { useSelector } from 'react-redux';
import TechnicianDashboard from '../components/dashboard/TechnicianDashboard';
import { Typography } from '@mui/material';

const DashboardPage = () => {
  const { user } = useSelector((state) => state.auth);

  if (!user) {
    return <Typography>Loading...</Typography>;
  }

  // You can create different dashboards based on user role
  switch (user.role) {
    case 'admin':
    case 'manager':
    case 'technician':
      return <TechnicianDashboard />;
    case 'end_user':
    default:
      return <TechnicianDashboard />; // Or EndUserDashboard
  }
};

export default DashboardPage;
