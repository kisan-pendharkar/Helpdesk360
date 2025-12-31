import React, { useEffect, useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  List,
  ListItem,
  Avatar,
  ListItemAvatar,
  ListItemText,
  Divider,
  FormControlLabel,
  Checkbox,
} from '@mui/material';
import { Send } from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchComments, addComment } from '../../store/slices/ticketSlice';
import { format } from 'date-fns';
import { toast } from 'react-toastify';

const CommentSection = ({ ticketId }) => {
  const dispatch = useDispatch();
  const { comments } = useSelector((state) => state.tickets);
  const { user } = useSelector((state) => state.auth);
  const [commentText, setCommentText] = useState('');
  const [isInternal, setIsInternal] = useState(false);

  const ticketComments = comments[ticketId] || [];

  useEffect(() => {
    dispatch(fetchComments(ticketId));
  }, [dispatch, ticketId]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;

    try {
      await dispatch(
        addComment({
          ticketId,
          comment: {
            comment: commentText,
            is_internal: isInternal,
          },
        })
      ).unwrap();
      setCommentText('');
      setIsInternal(false);
      toast.success('Comment added');
    } catch (error) {
      toast.error('Failed to add comment');
    }
  };

  const canAddInternalComments =
    user && ['admin', 'manager', 'technician'].includes(user.role);

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>
        Comments ({ticketComments.length})
      </Typography>

      <List>
        {ticketComments.map((comment, index) => (
          <React.Fragment key={comment.comment_id}>
            <ListItem alignItems="flex-start">
              <ListItemAvatar>
                <Avatar />
              </ListItemAvatar>
              <ListItemText
                primary={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Typography variant="subtitle2">User</Typography>
                    {comment.is_internal && (
                      <Typography
                        variant="caption"
                        sx={{
                          bgcolor: 'warning.light',
                          px: 1,
                          borderRadius: 1,
                        }}
                      >
                        Internal
                      </Typography>
                    )}
                    <Typography variant="caption" color="text.secondary">
                      {format(new Date(comment.created_at), 'PPp')}
                    </Typography>
                  </Box>
                }
                secondary={
                  <Typography variant="body2" sx={{ mt: 1 }}>
                    {comment.comment}
                  </Typography>
                }
              />
            </ListItem>
            {index < ticketComments.length - 1 && <Divider variant="inset" />}
          </React.Fragment>
        ))}
      </List>

      <Box component="form" onSubmit={handleSubmit} sx={{ mt: 3 }}>
        <TextField
          fullWidth
          multiline
          rows={3}
          placeholder="Add a comment..."
          value={commentText}
          onChange={(e) => setCommentText(e.target.value)}
        />
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            mt: 2,
          }}
        >
          {canAddInternalComments && (
            <FormControlLabel
              control={
                <Checkbox
                  checked={isInternal}
                  onChange={(e) => setIsInternal(e.target.checked)}
                />
              }
              label="Internal comment"
            />
          )}
          <Button
            type="submit"
            variant="contained"
            startIcon={<Send />}
            disabled={!commentText.trim()}
          >
            Add Comment
          </Button>
        </Box>
      </Box>
    </Paper>
  );
};

export default CommentSection;
