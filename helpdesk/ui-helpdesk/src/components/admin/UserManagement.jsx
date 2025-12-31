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
  Avatar,
  InputAdornment,
  Stack,
  Alert,
  Tabs,
  Tab,
  Menu,
  ListItemIcon,
  ListItemText,
} from '@mui/material';
import {
  Add,
  Edit,
  Delete,
  Block,
  CheckCircle,
  Lock,
  Search,
  Upload,
  FileDownload,
  MoreVert,
  Person,
  PersonOff,
  VpnKey,
  SupervisorAccount,
} from '@mui/icons-material';
import { userApi } from '../../api/userApi'; // Ensure this path is correct
import { toast } from 'react-toastify';

const UserManagement = () => {
  // --- STATE MANAGEMENT ---
  const [users, setUsers] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [tabValue, setTabValue] = useState(0);
  const [searchQuery, setSearchQuery] = useState('');

  // Dialog & Menu states
  const [dialogOpen, setDialogOpen] = useState(false);
  const [resetPasswordDialogOpen, setResetPasswordDialogOpen] = useState(false);
  const [selectedUser, setSelectedUser] = useState(null);
  const [menuAnchor, setMenuAnchor] = useState(null);

  // Form states
  const [editMode, setEditMode] = useState(false);
  const [newPassword, setNewPassword] = useState('');
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    role: 'end_user',
    department_id: '',
    phone: '',
  });

  const [filters, setFilters] = useState({
    role: '',
    status: '',
    department_id: '',
  });

  // --- EFFECTS ---
  useEffect(() => {
    loadUsers();
    loadDepartments();
    loadStats();
  }, [filters, tabValue]); // Reload when filters or tabs change

  // --- API CALLS ---
  const loadUsers = async () => {
    try {
      setLoading(true);
      const filterParams = { ...filters };
      
      // Map tabs to status
      if (tabValue === 1) filterParams.status = 'inactive';
      else if (tabValue === 2) filterParams.status = 'suspended';
      else if (tabValue === 0) filterParams.status = 'active';
      
      if (searchQuery) filterParams.search = searchQuery;

      const data = await userApi.getUsers(filterParams);
      setUsers(data);
    } catch (error) {
      console.error(error);
      toast.error('Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  const loadDepartments = async () => {
    try {
      const data = await userApi.getDepartments();
      setDepartments(data);
    } catch (error) {
      console.error('Failed to load departments:', error);
    }
  };

  const loadStats = async () => {
    try {
      const data = await userApi.getUserStats();
      setStats(data);
    } catch (error) {
      console.error('Failed to load stats:', error);
    }
  };

  // --- HANDLERS ---

  const handleOpenDialog = (user = null) => {
    if (user) {
      setEditMode(true);
      setSelectedUser(user);
      setFormData({
        email: user.email,
        password: '', // Don't fill password on edit
        first_name: user.first_name,
        last_name: user.last_name,
        role: user.role,
        department_id: user.department_id || '',
        phone: user.phone || '',
      });
    } else {
      setEditMode(false);
      setSelectedUser(null);
      setFormData({
        email: '',
        password: '',
        first_name: '',
        last_name: '',
        role: 'end_user',
        department_id: '',
        phone: '',
      });
    }
    setDialogOpen(true);
    handleMenuClose();
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setResetPasswordDialogOpen(false);
    setFormData({
      email: '',
      password: '',
      first_name: '',
      last_name: '',
      role: 'end_user',
      department_id: '',
      phone: '',
    });
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  // --- FIXED SUBMIT FUNCTION ---
  const handleSubmit = async () => {
    try {
      if (editMode) {
        const updateData = { ...formData };
        if (!updateData.password) delete updateData.password;
        
        await userApi.updateUser(selectedUser.user_id, updateData);
        toast.success('User updated successfully');
      } else {
        await userApi.createUser(formData);
        toast.success('User created successfully');
      }
      
      // FIX: Refresh data and close dialog
      loadUsers();
      loadStats();
      handleCloseDialog();
      
    } catch (error) {
      console.error(error);
      toast.error(editMode ? 'Failed to update user' : 'Failed to create user');
    }
  };

  const handleDeleteUser = async () => {
    if (!selectedUser) return;
    if (window.confirm(`Are you sure you want to delete ${selectedUser.first_name}?`)) {
      try {
        await userApi.deleteUser(selectedUser.user_id);
        toast.success('User deleted');
        loadUsers();
        loadStats();
      } catch (error) {
        toast.error('Failed to delete user');
      }
    }
    handleMenuClose();
  };

  const handleResetPasswordSubmit = async () => {
    try {
      await userApi.resetPassword(selectedUser.user_id, { password: newPassword });
      toast.success('Password reset successfully');
      setResetPasswordDialogOpen(false);
      setNewPassword('');
    } catch (error) {
      toast.error('Failed to reset password');
    }
  };

  // Menu Handlers
  const handleMenuOpen = (event, user) => {
    setMenuAnchor(event.currentTarget);
    setSelectedUser(user);
  };
  
  const handleMenuClose = () => {
    setMenuAnchor(null);
  };

  // --- RENDER HELPERS ---
  const getRoleColor = (role) => {
    switch (role) {
      case 'admin': return 'error';
      case 'technician': return 'primary';
      default: return 'default';
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      {/* 1. Header & Stats */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" fontWeight={700} sx={{ mb: 3 }}>
          User Management
        </Typography>
        
        {stats && (
          <Grid container spacing={3}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Avatar sx={{ bgcolor: 'primary.light', color: 'primary.main' }}><Person /></Avatar>
                  <Box>
                    <Typography color="textSecondary" variant="body2">Total Users</Typography>
                    <Typography variant="h5" fontWeight={700}>{stats.total_users}</Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Avatar sx={{ bgcolor: 'success.light', color: 'success.main' }}><CheckCircle /></Avatar>
                  <Box>
                    <Typography color="textSecondary" variant="body2">Active</Typography>
                    <Typography variant="h5" fontWeight={700}>{stats.active_users}</Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            {/* Add more stat cards as needed */}
          </Grid>
        )}
      </Box>

      {/* 2. Actions Bar */}
      <Paper sx={{ mb: 3, p: 2 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              size="small"
              placeholder="Search users..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && loadUsers()}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <Search color="action" />
                  </InputAdornment>
                ),
              }}
            />
          </Grid>
          <Grid item xs={12} md={6} sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
            <Button variant="outlined" startIcon={<FileDownload />}>
              Export
            </Button>
            <Button variant="contained" startIcon={<Add />} onClick={() => handleOpenDialog()}>
              Add User
            </Button>
          </Grid>
        </Grid>

        <Box sx={{ borderBottom: 1, borderColor: 'divider', mt: 2 }}>
          <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
            <Tab label="Active" />
            <Tab label="Inactive" />
            <Tab label="Suspended" />
          </Tabs>
        </Box>
      </Paper>

      {/* 3. User Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Name</TableCell>
              <TableCell>Role</TableCell>
              <TableCell>Department</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {loading ? (
              <TableRow><TableCell colSpan={5} align="center">Loading...</TableCell></TableRow>
            ) : users.length === 0 ? (
              <TableRow><TableCell colSpan={5} align="center">No users found</TableCell></TableRow>
            ) : (
              users.map((user) => (
                <TableRow key={user.user_id} hover>
                  <TableCell>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                      <Avatar>{user.first_name[0]}</Avatar>
                      <Box>
                        <Typography variant="subtitle2">{user.first_name} {user.last_name}</Typography>
                        <Typography variant="caption" color="textSecondary">{user.email}</Typography>
                      </Box>
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Chip 
                      label={user.role} 
                      size="small" 
                      color={getRoleColor(user.role)} 
                      variant="outlined"
                      sx={{ textTransform: 'capitalize' }}
                    />
                  </TableCell>
                  <TableCell>{user.department?.name || '-'}</TableCell>
                  <TableCell>
                     <Chip 
                      label={user.is_active ? 'Active' : 'Inactive'} 
                      size="small" 
                      color={user.is_active ? 'success' : 'default'} 
                    />
                  </TableCell>
                  <TableCell align="right">
                    <IconButton size="small" onClick={(e) => handleMenuOpen(e, user)}>
                      <MoreVert />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      {/* 4. Create/Edit Dialog */}
      <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
        <DialogTitle>{editMode ? 'Edit User' : 'Create New User'}</DialogTitle>
        <DialogContent dividers>
          <Grid container spacing={2} sx={{ mt: 0 }}>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="First Name" name="first_name" value={formData.first_name} onChange={handleChange} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Last Name" name="last_name" value={formData.last_name} onChange={handleChange} />
            </Grid>
            <Grid item xs={12}>
              <TextField fullWidth label="Email" name="email" type="email" value={formData.email} onChange={handleChange} disabled={editMode} />
            </Grid>
            {!editMode && (
              <Grid item xs={12}>
                <TextField fullWidth label="Password" name="password" type="password" value={formData.password} onChange={handleChange} />
              </Grid>
            )}
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>Role</InputLabel>
                <Select name="role" value={formData.role} label="Role" onChange={handleChange}>
                  <MenuItem value="end_user">End User</MenuItem>
                  <MenuItem value="technician">Technician</MenuItem>
                  <MenuItem value="admin">Admin</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth>
                <InputLabel>Department</InputLabel>
                <Select name="department_id" value={formData.department_id} label="Department" onChange={handleChange}>
                  <MenuItem value=""><em>None</em></MenuItem>
                  {departments.map(dept => (
                    <MenuItem key={dept.department_id} value={dept.department_id}>{dept.name}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12}>
              <TextField fullWidth label="Phone" name="phone" value={formData.phone} onChange={handleChange} />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog}>Cancel</Button>
          <Button onClick={handleSubmit} variant="contained">
            {editMode ? 'Update User' : 'Create User'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* 5. Action Menu */}
      <Menu anchorEl={menuAnchor} open={Boolean(menuAnchor)} onClose={handleMenuClose}>
        <MenuItem onClick={() => handleOpenDialog(selectedUser)}>
          <ListItemIcon><Edit fontSize="small" /></ListItemIcon>
          <ListItemText>Edit Details</ListItemText>
        </MenuItem>
        <MenuItem onClick={() => { setResetPasswordDialogOpen(true); handleMenuClose(); }}>
          <ListItemIcon><VpnKey fontSize="small" /></ListItemIcon>
          <ListItemText>Reset Password</ListItemText>
        </MenuItem>
        <MenuItem onClick={handleDeleteUser} sx={{ color: 'error.main' }}>
          <ListItemIcon><Delete fontSize="small" color="error" /></ListItemIcon>
          <ListItemText>Delete User</ListItemText>
        </MenuItem>
      </Menu>

      {/* 6. Reset Password Dialog */}
      <Dialog open={resetPasswordDialogOpen} onClose={() => setResetPasswordDialogOpen(false)}>
        <DialogTitle>Reset Password</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="New Password"
            type="password"
            fullWidth
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setResetPasswordDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleResetPasswordSubmit} variant="contained" color="warning">Reset</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default UserManagement;