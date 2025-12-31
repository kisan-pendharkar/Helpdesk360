import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Box,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import { useDispatch } from 'react-redux';
import { createServiceRequest } from '../../store/slices/catalogSlice';
import { toast } from 'react-toastify';

const RequestForm = ({ open, onClose, item }) => {
  const dispatch = useDispatch();
  const [formData, setFormData] = useState({
    justification: '',
    quantity: 1,
    priority: 'medium',
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async () => {
    if (!formData.justification.trim()) {
      toast.error('Please provide justification');
      return;
    }

    try {
      await dispatch(
        createServiceRequest({
          item_id: item.item_id,
          ...formData,
        })
      ).unwrap();
      toast.success(
        item.requires_approval
          ? 'Request submitted for approval'
          : 'Request submitted successfully'
      );
      onClose();
      setFormData({ justification: '', quantity: 1, priority: 'medium' });
    } catch (error) {
      toast.error('Failed to submit request');
    }
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Request: {item?.name}</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
          <Typography variant="body2" color="text.secondary">
            {item?.description}
          </Typography>

          {item?.requires_approval && (
            <Typography variant="body2" color="warning.main">
              This request requires approval from your manager.
            </Typography>
          )}

          <TextField
            label="Quantity"
            name="quantity"
            type="number"
            value={formData.quantity}
            onChange={handleChange}
            inputProps={{ min: 1 }}
            fullWidth
          />

          <FormControl fullWidth>
            <InputLabel>Priority</InputLabel>
            <Select
              name="priority"
              value={formData.priority}
              onChange={handleChange}
              label="Priority"
            >
              <MenuItem value="low">Low</MenuItem>
              <MenuItem value="medium">Medium</MenuItem>
              <MenuItem value="high">High</MenuItem>
            </Select>
          </FormControl>

          <TextField
            label="Justification"
            name="justification"
            value={formData.justification}
            onChange={handleChange}
            multiline
            rows={4}
            required
            fullWidth
            helperText="Explain why you need this item/service"
          />

          {item?.cost && (
            <Box>
              <Typography variant="subtitle2">Estimated Cost</Typography>
              <Typography variant="h6" color="primary">
                ${(item.cost * formData.quantity).toFixed(2)}
              </Typography>
            </Box>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button onClick={handleSubmit} variant="contained">
          Submit Request
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default RequestForm;
