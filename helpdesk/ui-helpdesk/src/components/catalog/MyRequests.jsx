import React, { useEffect } from 'react';
import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Typography,
  Box,
} from '@mui/material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchMyRequests } from '../../store/slices/catalogSlice';
import { format } from 'date-fns';
import LoadingSpinner from '../common/LoadingSpinner';

const MyRequests = () => {
  const dispatch = useDispatch();
  const { myRequests, loading } = useSelector((state) => state.catalog);

  useEffect(() => {
    dispatch(fetchMyRequests());
  }, [dispatch]);

  const getStatusColor = (status) => {
    const colors = {
      draft: 'default',
      submitted: 'info',
      pending_approval: 'warning',
      approved: 'success',
      rejected: 'error',
      in_progress: 'primary',
      completed: 'success',
      cancelled: 'default',
    };
    return colors[status] || 'default';
  };

  if (loading) return <LoadingSpinner />;

  return (
    <Paper sx={{ width: '100%', overflow: 'hidden' }}>
      <Box sx={{ p: 2 }}>
        <Typography variant="h6">My Service Requests</Typography>
      </Box>
      <TableContainer>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Request #</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Priority</TableCell>
              <TableCell>Quantity</TableCell>
              <TableCell>Submitted</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {myRequests.map((request) => (
              <TableRow key={request.request_id}>
                <TableCell>{request.request_number}</TableCell>
                <TableCell>
                  <Chip
                    label={request.status.replace('_', ' ')}
                    color={getStatusColor(request.status)}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <Chip label={request.priority} size="small" />
                </TableCell>
                <TableCell>{request.quantity}</TableCell>
                <TableCell>
                  {format(new Date(request.created_at), 'MMM dd, yyyy')}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
};

export default MyRequests;
