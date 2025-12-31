import React, { useEffect, useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  Chip,
  Button,
  Divider,
  ButtonGroup,
} from '@mui/material';
import { ThumbUp, ThumbDown, Visibility } from '@mui/icons-material';
import { useParams } from 'react-router-dom';
import { knowledgeBaseApi } from '../../api/knowledgeBaseApi';
import { format } from 'date-fns';
import LoadingSpinner from '../common/LoadingSpinner';
import { toast } from 'react-toastify';

const ArticleDetail = () => {
  const { articleId } = useParams();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadArticle();
  }, [articleId]);

  const loadArticle = async () => {
    try {
      setLoading(true);
      const data = await knowledgeBaseApi.getArticleById(articleId);
      setArticle(data);
    } catch (error) {
      console.error('Failed to load article:', error);
      toast.error('Failed to load article');
    } finally {
      setLoading(false);
    }
  };

  const handleFeedback = async (helpful) => {
    try {
      await knowledgeBaseApi.recordFeedback(articleId, helpful);
      toast.success('Thank you for your feedback!');
      loadArticle(); // Reload to get updated counts
    } catch (error) {
      toast.error('Failed to submit feedback');
    }
  };

  if (loading) return <LoadingSpinner />;
  if (!article) return <Typography>Article not found</Typography>;

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        {article.title}
      </Typography>

      <Box sx={{ display: 'flex', gap: 2, mb: 3, alignItems: 'center' }}>
        <Chip
          icon={<Visibility />}
          label={`${article.view_count} views`}
          size="small"
        />
        <Chip label={`👍 ${article.helpful_count}`} size="small" />
        <Chip label={`👎 ${article.not_helpful_count}`} size="small" />
        {article.published_at && (
          <Typography variant="caption" color="text.secondary">
            Published {format(new Date(article.published_at), 'PPP')}
          </Typography>
        )}
      </Box>

      {article.summary && (
        <Box sx={{ mb: 3, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
          <Typography variant="body1" fontWeight="medium">
            Summary
          </Typography>
          <Typography variant="body2">{article.summary}</Typography>
        </Box>
      )}

      <Divider sx={{ my: 3 }} />

      <Box
        sx={{ mb: 4 }}
        dangerouslySetInnerHTML={{ __html: article.content }}
      />

      <Divider sx={{ my: 3 }} />

      <Box sx={{ textAlign: 'center' }}>
        <Typography variant="h6" gutterBottom>
          Was this article helpful?
        </Typography>
        <ButtonGroup variant="outlined">
          <Button
            startIcon={<ThumbUp />}
            onClick={() => handleFeedback(true)}
            color="success"
          >
            Yes
          </Button>
          <Button
            startIcon={<ThumbDown />}
            onClick={() => handleFeedback(false)}
            color="error"
          >
            No
          </Button>
        </ButtonGroup>
      </Box>
    </Paper>
  );
};

export default ArticleDetail;
