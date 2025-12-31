import React, { useEffect, useState } from 'react';
import {
  Box,
  Typography,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import { Add } from '@mui/icons-material';
import { changeApi } from '../api/changeApi';
import { format } from 'date-fns';
import LoadingSpinner from '../components/common/LoadingSpinner';

const ChangesPage = () => {
  const [changes, setChanges] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadChanges();
  }, []);

  const loadChanges = async () => {
    try {
      setLoading(true);
      const data = await changeApi.getChanges({});
      setChanges(data);
    } catch (error) {
      console.error('Failed to load changes:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      draft: 'default',
      submitted: 'info',
      review: 'warning',
      approved: 'success',
      rejected: 'error',
      scheduled: 'primary',
      in_progress: 'warning',
      completed: 'success',
      cancelled: 'default',
    };
    return colors[status] || 'default';
  };

  if (loading) return <LoadingSpinner />;

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Change Management</Typography>
        <Button variant="contained" startIcon={<Add />}>
          Create Change
        </Button>
      </Box>

      <Paper sx={{ width: '100%', overflow: 'hidden' }}>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Change #</TableCell>
                <TableCell>Title</TableCell>
                <TableCell>Type</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Priority</TableCell>
                <TableCell>Scheduled Start</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {changes.map((change) => (
                <TableRow key={change.change_id} hover>
                  <TableCell>{change.change_number}</TableCell>
                  <TableCell>{change.title}</TableCell>
                  <TableCell>
                    <Chip label={change.change_type} size="small" />
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={change.status}
                      color={getStatusColor(change.status)}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>
                    <Chip label={change.priority} size="small" />
                  </TableCell>
                  <TableCell>
                    {change.scheduled_start
                      ? format(new Date(change.scheduled_start), 'PPp')
                      : 'Not scheduled'}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Box>
  );
};

export default ChangesPage;
