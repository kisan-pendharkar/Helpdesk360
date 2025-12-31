import React from 'react';
import {
  Box,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  FormControlLabel,
  Checkbox,
  Button,
} from '@mui/material';
import { Search, Clear } from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { setFilters } from '../../store/slices/ticketSlice';

const TicketFilters = () => {
  const dispatch = useDispatch();
  const { filters } = useSelector((state) => state.tickets);

  const handleFilterChange = (field, value) => {
    dispatch(setFilters({ [field]: value }));
  };

  const handleClearFilters = () => {
    dispatch(
      setFilters({
        status: null,
        priority: null,
        assigned_to_me: false,
        search: '',
      })
    );
  };

  return (
    <Box sx={{ display: 'flex', gap: 2, mb: 3, flexWrap: 'wrap' }}>
      <TextField
        label="Search"
        value={filters.search}
        onChange={(e) => handleFilterChange('search', e.target.value)}
        size="small"
        sx={{ minWidth: 200 }}
        InputProps={{
          startAdornment: <Search sx={{ mr: 1, color: 'action.active' }} />,
        }}
      />

      <FormControl size="small" sx={{ minWidth: 150 }}>
        <InputLabel>Status</InputLabel>
        <Select
          value={filters.status || ''}
          onChange={(e) => handleFilterChange('status', e.target.value || null)}
          label="Status"
        >
          <MenuItem value="">All</MenuItem>
          <MenuItem value="open">Open</MenuItem>
          <MenuItem value="assigned">Assigned</MenuItem>
          <MenuItem value="in_progress">In Progress</MenuItem>
          <MenuItem value="resolved">Resolved</MenuItem>
          <MenuItem value="closed">Closed</MenuItem>
        </Select>
      </FormControl>

      <FormControl size="small" sx={{ minWidth: 150 }}>
        <InputLabel>Priority</InputLabel>
        <Select
          value={filters.priority || ''}
          onChange={(e) => handleFilterChange('priority', e.target.value || null)}
          label="Priority"
        >
          <MenuItem value="">All</MenuItem>
          <MenuItem value="low">Low</MenuItem>
          <MenuItem value="medium">Medium</MenuItem>
          <MenuItem value="high">High</MenuItem>
          <MenuItem value="critical">Critical</MenuItem>
        </Select>
      </FormControl>

      <FormControlLabel
        control={
          <Checkbox
            checked={filters.assigned_to_me}
            onChange={(e) =>
              handleFilterChange('assigned_to_me', e.target.checked)
            }
          />
        }
        label="Assigned to me"
      />

      <Button
        variant="outlined"
        startIcon={<Clear />}
        onClick={handleClearFilters}
      >
        Clear Filters
      </Button>
    </Box>
  );
};

export default TicketFilters;
