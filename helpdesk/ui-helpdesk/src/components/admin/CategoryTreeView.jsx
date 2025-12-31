import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  Chip,
  IconButton,
  Collapse,
} from '@mui/material';
import {
  ExpandMore,
  ChevronRight,
  Category as CategoryIcon,
  Folder,
  FolderOpen,
} from '@mui/icons-material';
import { categoryApi } from '../../api/categoryApi';
import { toast } from 'react-toastify';

const TreeNode = ({ node, level = 0 }) => {
  const [expanded, setExpanded] = useState(level === 0);

  return (
    <Box>
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          py: 1,
          pl: level * 3,
          '&:hover': { bgcolor: 'action.hover' },
          cursor: node.children?.length > 0 ? 'pointer' : 'default',
        }}
        onClick={() => node.children?.length > 0 && setExpanded(!expanded)}
      >
        {node.children?.length > 0 ? (
          expanded ? <ExpandMore /> : <ChevronRight />
        ) : (
          <Box sx={{ width: 24 }} />
        )}

        {node.children?.length > 0 ? (
          expanded ? <FolderOpen sx={{ mx: 1 }} /> : <Folder sx={{ mx: 1 }} />
        ) : (
          <CategoryIcon sx={{ mx: 1 }} />
        )}

        <Typography sx={{ flexGrow: 1 }}>{node.name}</Typography>

        <Chip
          label={`${node.ticket_count} tickets`}
          size="small"
          color={node.ticket_count > 0 ? 'primary' : 'default'}
          variant="outlined"
          sx={{ mr: 1 }}
        />

        {!node.is_active && (
          <Chip label="Inactive" size="small" color="error" sx={{ mr: 1 }} />
        )}
      </Box>

      {node.children?.length > 0 && (
        <Collapse in={expanded}>
          {node.children.map((child) => (
            <TreeNode key={child.category_id} node={child} level={level + 1} />
          ))}
        </Collapse>
      )}
    </Box>
  );
};

const CategoryTreeView = ({ open, onClose }) => {
  const [treeData, setTreeData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (open) {
      loadTreeData();
    }
  }, [open]);

  const loadTreeData = async () => {
    try {
      setLoading(true);
      const data = await categoryApi.getCategoryTree();
      setTreeData(data);
    } catch (error) {
      toast.error('Failed to load category tree');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>Category Tree View</DialogTitle>
      <DialogContent>
        {loading ? (
          <Typography>Loading...</Typography>
        ) : treeData.length === 0 ? (
          <Typography>No categories found</Typography>
        ) : (
          <Box>
            {treeData.map((node) => (
              <TreeNode key={node.category_id} node={node} />
            ))}
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
};

export default CategoryTreeView;