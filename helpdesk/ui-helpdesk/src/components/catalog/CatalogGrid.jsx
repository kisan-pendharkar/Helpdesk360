import React, { useEffect, useState } from 'react';
import {
  Grid,
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  Box,
  Chip,
  CardMedia,
} from '@mui/material';
import { ShoppingCart, CheckCircle } from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchCatalogItems } from '../../store/slices/catalogSlice';
import LoadingSpinner from '../common/LoadingSpinner';
import RequestForm from './RequestForm';

const CatalogGrid = () => {
  const dispatch = useDispatch();
  const { items, loading } = useSelector((state) => state.catalog);
  const [selectedItem, setSelectedItem] = useState(null);
  const [formOpen, setFormOpen] = useState(false);

  useEffect(() => {
    dispatch(fetchCatalogItems());
  }, [dispatch]);

  const handleRequest = (item) => {
    setSelectedItem(item);
    setFormOpen(true);
  };

  if (loading) return <LoadingSpinner />;

  return (
    <>
      <Grid container spacing={3}>
        {items.map((item) => (
          <Grid item xs={12} sm={6} md={4} key={item.item_id}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              {item.icon_url && (
                <CardMedia
                  component="img"
                  height="140"
                  image={item.icon_url}
                  alt={item.name}
                />
              )}
              <CardContent sx={{ flexGrow: 1 }}>
                <Typography gutterBottom variant="h6" component="div">
                  {item.name}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {item.description}
                </Typography>
                <Box sx={{ mt: 2, display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  <Chip label={item.category} size="small" />
                  {item.requires_approval && (
                    <Chip
                      label="Requires Approval"
                      size="small"
                      color="warning"
                      icon={<CheckCircle />}
                    />
                  )}
                </Box>
                {item.estimated_delivery_days && (
                  <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                    Estimated delivery: {item.estimated_delivery_days} days
                  </Typography>
                )}
                {item.cost && (
                  <Typography variant="h6" color="primary" sx={{ mt: 1 }}>
                    ${item.cost}
                  </Typography>
                )}
              </CardContent>
              <CardActions>
                <Button
                  size="small"
                  variant="contained"
                  startIcon={<ShoppingCart />}
                  onClick={() => handleRequest(item)}
                  fullWidth
                >
                  Request
                </Button>
              </CardActions>
            </Card>
          </Grid>
        ))}
      </Grid>

      {selectedItem && (
        <RequestForm
          open={formOpen}
          onClose={() => setFormOpen(false)}
          item={selectedItem}
        />
      )}
    </>
  );
};

export default CatalogGrid;
