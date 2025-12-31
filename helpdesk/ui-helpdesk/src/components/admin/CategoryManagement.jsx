import React, { useState, useEffect } from 'react';
import {
  Box,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Typography,
  Tooltip,
  Grid,
  Card,
  CardContent,
  Checkbox,
  Alert,
  Tabs,
  Tab,
  Stack,
  Badge,
} from '@mui/material';
import {
  Add,
  Edit,
  Delete,
  CheckCircle,
  Block,
  Category as CategoryIcon,
  Upload,
  DeleteSweep,
  FileDownload,
} from '@mui/icons-material';
import { categoryApi } from '../../api/categoryApi';
import { toast } from 'react-toastify';

const CategoryManagement = () => {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [tabValue, setTabValue] = useState(0);
  
  // Dialog states
  const [dialogOpen, setDialogOpen] = useState(false);
  const [bulkDialogOpen, setBulkDialogOpen] = useState(false);
  
  // Form states
  const [editMode, setEditMode] = useState(false);
  const [currentCategory, setCurrentCategory] = useState(null);
  const [selectedCategories, setSelectedCategories] = useState([]);
  const [bulkText, setBulkText] = useState('');
  
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    parent_category_id: '',
    icon: '',
  });

  useEffect(() => {
    loadCategories();
  }, [tabValue]);

  const loadCategories = async () => {
    try {
      setLoading(true);
      const includeInactive = tabValue === 1;
      const data = await categoryApi.getCategories(includeInactive);
      setCategories(data);
    } catch (error) {
      toast.error('Failed to load categories');
    } finally {
      setLoading(false);
    }
  };

  // ========== CRUD Operations ==========

  const handleOpenDialog = (category = null) => {
    if (category) {
      setEditMode(true);
      setCurrentCategory(category);
      setFormData({
        name: category.name,
        description: category.description || '',
        parent_category_id: category.parent_category_id || '',
        icon: category.icon || '',
      });
    } else {
      setEditMode(false);
      setCurrentCategory(null);
      setFormData({
        name: '',
        description: '',
        parent_category_id: '',
        icon: '',
      });
    }
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setFormData({
      name: '',
      description: '',
      parent_category_id: '',
      icon: '',
    });
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async () => {
    try {
      if (editMode) {
        await categoryApi.updateCategory(currentCategory.category_id, formData);
        toast.success('Category updated successfully');
      } else {
        await categoryApi.createCategory(formData);
        toast.success('Category created successfully');
      }
      handleCloseDialog();
      loadCategories();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const handleDelete = async (categoryId, categoryName) => {
    if (!window.confirm(`Are you sure you want to deactivate "${categoryName}"?`)) {
      return;
    }

    try {
      await categoryApi.deleteCategory(categoryId, false);
      toast.success('Category deactivated');
      loadCategories();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to deactivate category');
    }
  };

  const handleActivate = async (categoryId) => {
    try {
      await categoryApi.activateCategory(categoryId);
      toast.success('Category activated');
      loadCategories();
    } catch (error) {
      toast.error('Failed to activate category');
    }
  };

  // ========== Bulk Operations ==========

  const handleBulkCreate = async () => {
    try {
      const lines = bulkText.trim().split('\n');
      const categoriesData = lines.map(line => {
        const parts = line.split('|');
        return {
          name: parts[0]?.trim(),
          description: parts[1]?.trim() || null,
          icon: parts[2]?.trim() || null,
        };
      }).filter(cat => cat.name);

      if (categoriesData.length === 0) {
        toast.error('No valid categories to create');
        return;
      }

      await categoryApi.createBulkCategories({ categories: categoriesData });
      toast.success(`Created ${categoriesData.length} categories`);
      setBulkDialogOpen(false);
      setBulkText('');
      loadCategories();
    } catch (error) {
      toast.error('Bulk creation failed');
    }
  };

  const toggleSelectCategory = (categoryId) => {
    if (selectedCategories.includes(categoryId)) {
      setSelectedCategories(selectedCategories.filter(id => id !== categoryId));
    } else {
      setSelectedCategories([...selectedCategories, categoryId]);
    }
  };

  const selectAllCategories = () => {
    const activeCategories = categories.filter(cat => cat.is_active);
    if (selectedCategories.length === activeCategories.length) {
      setSelectedCategories([]);
    } else {
      setSelectedCategories(activeCategories.map(cat => cat.category_id));
    }
  };

  const handleExport = () => {
    const csv = ['Name,Description,Icon,Status,Ticket Count'];
    categories.forEach(cat => {
      csv.push(`"${cat.name}","${cat.description || ''}","${cat.icon || ''}","${cat.is_active ? 'Active' : 'Inactive'}",${cat.ticket_count || 0}`);
    });
    
    const blob = new Blob([csv.join('\n')], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `categories_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
  };

  const parentCategories = categories.filter((cat) => !cat.parent_category_id && cat.is_active);

  return (
    <Box>
      {/* Header */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Typography variant="h4">Category Management</Typography>
            <Stack direction="row" spacing={2}>
              <Button
                variant="outlined"
                startIcon={<Upload />}
                onClick={() => setBulkDialogOpen(true)}
              >
                Bulk Create
              </Button>
              <Button
                variant="outlined"
                startIcon={<FileDownload />}
                onClick={handleExport}
              >
                Export
              </Button>
              <Button
                variant="contained"
                startIcon={<Add />}
                onClick={() => handleOpenDialog()}
              >
                Add Category
              </Button>
            </Stack>
          </Box>
        </Grid>

        {/* Stats Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Categories
              </Typography>
              <Typography variant="h4">{categories.length}</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active
              </Typography>
              <Typography variant="h4" color="success.main">
                {categories.filter(c => c.is_active).length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tabs */}
      <Paper sx={{ mb: 2 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="Active Categories" />
          <Tab label="Inactive Categories" />
        </Tabs>
      </Paper>

      {/* Categories Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell padding="checkbox">
                <Checkbox
                  checked={
                    selectedCategories.length === categories.filter(c => c.is_active).length &&
                    categories.filter(c => c.is_active).length > 0
                  }
                  onChange={selectAllCategories}
                  disabled={tabValue === 1}
                />
              </TableCell>
              <TableCell>Name</TableCell>
              <TableCell>Description</TableCell>
              <TableCell>Icon</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {categories.map((category) => (
              <TableRow 
                key={category.category_id}
                selected={selectedCategories.includes(category.category_id)}
              >
                <TableCell padding="checkbox">
                  <Checkbox
                    checked={selectedCategories.includes(category.category_id)}
                    onChange={() => toggleSelectCategory(category.category_id)}
                    disabled={!category.is_active}
                  />
                </TableCell>
                <TableCell>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    {category.icon && <CategoryIcon />}
                    <Typography>{category.name}</Typography>
                  </Box>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" noWrap sx={{ maxWidth: 300 }}>
                    {category.description || '-'}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Chip label={category.icon || 'None'} size="small" variant="outlined" />
                </TableCell>
                <TableCell>
                  <Chip
                    label={category.is_active ? 'Active' : 'Inactive'}
                    color={category.is_active ? 'success' : 'default'}
                    size="small"
                  />
                </TableCell>
                <TableCell align="right">
                  <Tooltip title="Edit">
                    <IconButton
                      size="small"
                      onClick={() => handleOpenDialog(category)}
                    >
                      <Edit />
                    </IconButton>
                  </Tooltip>
                  {category.is_active ? (
                    <Tooltip title="Deactivate">
                      <IconButton
                        size="small"
                        color="error"
                        onClick={() => handleDelete(category.category_id, category.name)}
                      >
                        <Block />
                      </IconButton>
                    </Tooltip>
                  ) : (
                    <Tooltip title="Activate">
                      <IconButton
                        size="small"
                        color="success"
                        onClick={() => handleActivate(category.category_id)}
                      >
                        <CheckCircle />
                      </IconButton>
                    </Tooltip>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {editMode ? 'Edit Category' : 'Create Category'}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
            <TextField
              label="Name"
              name="name"
              value={formData.name}
              onChange={handleChange}
              required
              fullWidth
              autoFocus
            />

            <TextField
              label="Description"
              name="description"
              value={formData.description}
              onChange={handleChange}
              multiline
              rows={3}
              fullWidth
            />

            <FormControl fullWidth>
              <InputLabel>Parent Category (Optional)</InputLabel>
              <Select
                name="parent_category_id"
                value={formData.parent_category_id}
                onChange={handleChange}
                label="Parent Category (Optional)"
              >
                <MenuItem value="">
                  <em>None (Top Level)</em>
                </MenuItem>
                {parentCategories.map((cat) => (
                  <MenuItem key={cat.category_id} value={cat.category_id}>
                    {cat.name}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <TextField
              label="Icon (Material-UI icon name)"
              name="icon"
              value={formData.icon}
              onChange={handleChange}
              fullWidth
              helperText="Examples: computer, wifi, email, apps, security"
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSubmit} variant="contained" disabled={!formData.name}>
            {editMode ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Bulk Create Dialog */}
      <Dialog open={bulkDialogOpen} onClose={() => setBulkDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>Bulk Create Categories</DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mb: 2 }}>
            Enter one category per line. Format: Name | Description | Icon
            <br />
            Example: Hardware | Hardware issues | computer
          </Alert>
          <TextField
            label="Categories (one per line)"
            value={bulkText}
            onChange={(e) => setBulkText(e.target.value)}
            multiline
            rows={15}
            fullWidth
            placeholder="Hardware | Hardware related issues | computer
Software | Software installation and issues | apps
Network | Network connectivity problems | wifi
Email | Email access and configuration | email"
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setBulkDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleBulkCreate} variant="contained">
            Create Categories
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default CategoryManagement;