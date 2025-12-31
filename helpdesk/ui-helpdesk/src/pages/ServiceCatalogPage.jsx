import React, { useState } from 'react';
import { Box, Typography, Tabs, Tab } from '@mui/material';
import CatalogGrid from '../components/catalog/CatalogGrid';
import MyRequests from '../components/catalog/MyRequests';

const ServiceCatalogPage = () => {
  const [tabValue, setTabValue] = useState(0);

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Service Catalog
      </Typography>

      <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)} sx={{ mb: 3 }}>
        <Tab label="Available Services" />
        <Tab label="My Requests" />
      </Tabs>

      {tabValue === 0 && <CatalogGrid />}
      {tabValue === 1 && <MyRequests />}
    </Box>
  );
};

export default ServiceCatalogPage;
