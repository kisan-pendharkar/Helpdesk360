import React from 'react';
import { Box, Typography, Paper } from '@mui/material';

const SystemSettings = () => {
  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        System Settings
      </Typography>
      <Typography color="text.secondary">
        System settings features coming soon...
      </Typography>
    </Paper>
  );
};

export default SystemSettings;