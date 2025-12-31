import React, { useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Chip,
  Grid,
  Divider,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import { Edit, Comment } from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { useParams } from 'react-router-dom';
import { fetchTicketById, updateTicket } from '../../store/slices/ticketSlice';
import { format } from 'date-fns';
import LoadingSpinner from '../common/LoadingSpinner';
import CommentSection from './CommentSection';
import { toast } from 'react-toastify';

const TicketDetail = () => {
  const { ticketId } = useParams();
  const dispatch = useDispatch();
  const { currentTicket, loading } = useSelector((state) => state.tickets);
  const { user } = useSelector((state) => state.auth);

  const [isEditing, setIsEditing] = React.useState(false);
  const [editData, setEditData] = React.useState({});

  useEffect(() => {
    dispatch(fetchTicketById(ticketId));
  }, [dispatch, ticketId]);

  useEffect(() => {
    if (currentTicket) {
      setEditData({
        status: currentTicket.status,
        priority: currentTicket.priority,
      });
    }
  }, [currentTicket]);

  const handleUpdate = async () => {
    try {
      await dispatch(updateTicket({ ticketId, data: editData })).unwrap();
      toast.success('Ticket updated successfully');
      setIsEditing(false);
    } catch (error) {
      toast.error('Failed to update ticket');
    }
  };

  const canEdit = user && ['admin', 'manager', 'technician'].includes(user.role);

  if (loading || !currentTicket) return <LoadingSpinner />;

  return (
    <Box>
      <Paper sx={{ p: 3, mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
          <Typography variant="h5">{currentTicket.ticket_number}</Typography>
          {canEdit && (
            <Button
              startIcon={<Edit />}
              onClick={() => setIsEditing(!isEditing)}
              variant={isEditing ? 'contained' : 'outlined'}
            >
              {isEditing ? 'Cancel Edit' : 'Edit'}
            </Button>
          )}
        </Box>

        <Typography variant="h6" gutterBottom>
          {currentTicket.title}
        </Typography>

        <Grid container spacing={2} sx={{ mt: 2 }}>
          <Grid item xs={12} md={6}>
            <Typography variant="body2" color="text.secondary">
              Status
            </Typography>
            {isEditing ? (
              <FormControl size="small" fullWidth sx={{ mt: 1 }}>
                <Select
                  value={editData.status}
                  onChange={(e) =>
                    setEditData({ ...editData, status: e.target.value })
                  }
                >
                  <MenuItem value="open">Open</MenuItem>
                  <MenuItem value="assigned">Assigned</MenuItem>
                  <MenuItem value="in_progress">In Progress</MenuItem>
                  <MenuItem value="pending">Pending</MenuItem>
                  <MenuItem value="resolved">Resolved</MenuItem>
                  <MenuItem value="closed">Closed</MenuItem>
                </Select>
              </FormControl>
            ) : (
              <Chip label={currentTicket.status} color="primary" sx={{ mt: 1 }} />
            )}
          </Grid>

          <Grid item xs={12} md={6}>
            <Typography variant="body2" color="text.secondary">
              Priority
            </Typography>
            {isEditing ? (
              <FormControl size="small" fullWidth sx={{ mt: 1 }}>
                <Select
                  value={editData.priority}
                  onChange={(e) =>
                    setEditData({ ...editData, priority: e.target.value })
                  }
                >
                  <MenuItem value="low">Low</MenuItem>
                  <MenuItem value="medium">Medium</MenuItem>
                  <MenuItem value="high">High</MenuItem>
                  <MenuItem value="critical">Critical</MenuItem>
                </Select>
              </FormControl>
            ) : (
              <Chip
                label={currentTicket.priority}
                color="warning"
                sx={{ mt: 1 }}
              />
            )}
          </Grid>

          <Grid item xs={12} md={6}>
            <Typography variant="body2" color="text.secondary">
              Created
            </Typography>
            <Typography>
              {format(new Date(currentTicket.created_at), 'PPpp')}
            </Typography>
          </Grid>

          <Grid item xs={12} md={6}>
            <Typography variant="body2" color="text.secondary">
              Channel
            </Typography>
            <Typography>{currentTicket.channel}</Typography>
          </Grid>

          {currentTicket.sla_due_date && (
            <Grid item xs={12} md={6}>
              <Typography variant="body2" color="text.secondary">
                SLA Due Date
              </Typography>
              <Typography>
                {format(new Date(currentTicket.sla_due_date), 'PPpp')}
              </Typography>
            </Grid>
          )}
        </Grid>

        {isEditing && (
          <Box sx={{ mt: 3 }}>
            <Button variant="contained" onClick={handleUpdate} sx={{ mr: 2 }}>
              Save Changes
            </Button>
            <Button onClick={() => setIsEditing(false)}>Cancel</Button>
          </Box>
        )}

        <Divider sx={{ my: 3 }} />

        <Typography variant="body2" color="text.secondary" gutterBottom>
          Description
        </Typography>
        <Typography>{currentTicket.description}</Typography>
      </Paper>

      <CommentSection ticketId={ticketId} />
    </Box>
  );
};

export default TicketDetail;
