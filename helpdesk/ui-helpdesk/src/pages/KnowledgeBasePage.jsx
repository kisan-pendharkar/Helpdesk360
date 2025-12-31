import React, { useState } from 'react';
import { Box, Typography, Button } from '@mui/material';
import { Add } from '@mui/icons-material';
import { useSelector } from 'react-redux';
import ArticleList from '../components/knowledge/ArticleList';
import ArticleEditor from '../components/knowledge/ArticleEditor';

const KnowledgeBasePage = () => {
  const { user } = useSelector((state) => state.auth);
  const [editorOpen, setEditorOpen] = useState(false);

  const canCreateArticle =
    user && ['admin', 'manager', 'technician'].includes(user.role);

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Knowledge Base</Typography>
        {canCreateArticle && (
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => setEditorOpen(true)}
          >
            Create Article
          </Button>
        )}
      </Box>

      <ArticleList />

      {canCreateArticle && (
        <ArticleEditor
          open={editorOpen}
          onClose={() => setEditorOpen(false)}
          onSuccess={() => window.location.reload()}
        />
      )}
    </Box>
  );
};

export default KnowledgeBasePage;
