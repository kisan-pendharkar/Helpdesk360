import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import { knowledgeBaseApi } from '../../api/knowledgeBaseApi';
import { toast } from 'react-toastify';

const ArticleEditor = ({ open, onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    title: '',
    content: '',
    summary: '',
    keywords: '',
    status: 'draft',
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async () => {
    if (!formData.title.trim() || !formData.content.trim()) {
      toast.error('Title and content are required');
      return;
    }

    try {
      await knowledgeBaseApi.createArticle(formData);
      toast.success('Article created successfully');
      onClose();
      onSuccess && onSuccess();
      setFormData({
        title: '',
        content: '',
        summary: '',
        keywords: '',
        status: 'draft',
      });
    } catch (error) {
      toast.error('Failed to create article');
    }
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>Create Knowledge Article</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
          <TextField
            label="Title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            required
            fullWidth
          />

          <TextField
            label="Summary"
            name="summary"
            value={formData.summary}
            onChange={handleChange}
            multiline
            rows={2}
            fullWidth
          />

          <TextField
            label="Content"
            name="content"
            value={formData.content}
            onChange={handleChange}
            multiline
            rows={10}
            required
            fullWidth
          />

          <TextField
            label="Keywords (comma-separated)"
            name="keywords"
            value={formData.keywords}
            onChange={handleChange}
            fullWidth
            helperText="e.g., password, reset, login"
          />

          <FormControl fullWidth>
            <InputLabel>Status</InputLabel>
            <Select
              name="status"
              value={formData.status}
              onChange={handleChange}
              label="Status"
            >
              <MenuItem value="draft">Draft</MenuItem>
              <MenuItem value="published">Published</MenuItem>
            </Select>
          </FormControl>
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button onClick={handleSubmit} variant="contained">
          Create Article
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default ArticleEditor;
