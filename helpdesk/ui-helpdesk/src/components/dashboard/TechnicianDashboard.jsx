import React, { useEffect, useState } from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  useTheme,
  alpha,
  Container,
  Chip,
  Avatar,
  Divider
} from '@mui/material';
import {
  AssignmentOutlined,
  CheckCircleOutline,
  ScheduleOutlined,
  TrendingUpOutlined,
  MoreVert
} from '@mui/icons-material';
import { analyticsApi } from '../../api/analyticsApi';
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer, 
  Legend, 
  Tooltip 
} from 'recharts';

// --- Styled Components ---

// 1. Custom Tooltip for Recharts (Makes charts look pro)
const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    return (
      <Paper 
        elevation={3} 
        sx={{ 
          p: 1.5, 
          bgcolor: 'rgba(255, 255, 255, 0.95)', 
          border: '1px solid #f0f0f0',
          backdropFilter: 'blur(4px)'
        }}
      >
        <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
          {payload[0].name}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {payload[0].value} Tickets
        </Typography>
      </Paper>
    );
  }
  return null;
};

// 2. Modern Stat Card
const StatCard = ({ title, value, icon, color, gradient }) => (
  <Card
    elevation={0}
    sx={{
      height: '100%',
      borderRadius: 4,
      border: '1px solid',
      borderColor: 'divider',
      background: 'white',
      position: 'relative',
      overflow: 'hidden',
      transition: 'all 0.3s ease',
      '&:hover': {
        transform: 'translateY(-4px)',
        boxShadow: '0 12px 24px -10px rgba(0,0,0,0.1)',
        borderColor: alpha(color, 0.3),
      },
    }}
  >
    {/* Decorative background circle */}
    <Box
      sx={{
        position: 'absolute',
        top: -20,
        right: -20,
        width: 100,
        height: 100,
        borderRadius: '50%',
        background: gradient,
        opacity: 0.1,
        zIndex: 0,
      }}
    />
    
    <CardContent sx={{ position: 'relative', zIndex: 1, p: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="body2" fontWeight={600} color="text.secondary" sx={{ mb: 1, textTransform: 'uppercase', letterSpacing: 0.5 }}>
            {title}
          </Typography>
          <Typography variant="h3" fontWeight={700} sx={{ color: '#2D3748' }}>
            {value}
          </Typography>
        </Box>
        <Box
          sx={{
            p: 1.5,
            borderRadius: 3,
            background: `linear-gradient(135deg, ${alpha(color, 0.1)} 0%, ${alpha(color, 0.2)} 100%)`,
            color: color,
            display: 'flex',
            boxShadow: `0 4px 12px ${alpha(color, 0.15)}`
          }}
        >
          {React.cloneElement(icon, { fontSize: 'medium' })}
        </Box>
      </Box>
    </CardContent>
  </Card>
);

const TechnicianDashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const theme = useTheme();

  useEffect(() => {
    loadMetrics();
  }, []);

  const loadMetrics = async () => {
    try {
      const endDate = new Date().toISOString();
      const startDate = new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString();
      const data = await analyticsApi.getDashboardMetrics(startDate, endDate);
      setMetrics(data);
    } catch (error) {
      console.error('Failed to load metrics:', error);
    }
  };

  if (!metrics) return <Box sx={{ p: 5 }}><Typography>Loading Analytics...</Typography></Box>;

  // Configuration for Cards
  const statCards = [
    {
      title: 'Total Tickets',
      value: metrics.ticket_metrics.total_tickets,
      icon: <AssignmentOutlined />,
      color: '#3B82F6', // Blue
      gradient: 'linear-gradient(135deg, #3B82F6 0%, #2563EB 100%)',
    },
    {
      title: 'Pending',
      value: metrics.ticket_metrics.open_tickets,
      icon: <ScheduleOutlined />,
      color: '#F59E0B', // Amber
      gradient: 'linear-gradient(135deg, #F59E0B 0%, #D97706 100%)',
    },
    {
      title: 'Resolved',
      value: metrics.ticket_metrics.resolved_tickets,
      icon: <CheckCircleOutline />,
      color: '#10B981', // Emerald
      gradient: 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
    },
    {
      title: 'Closed',
      value: metrics.ticket_metrics.closed_tickets,
      icon: <TrendingUpOutlined />,
      color: '#8B5CF6', // Violet
      gradient: 'linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)',
    },
  ];

  const CHART_COLORS = ['#6366F1', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6'];

  return (
    // FULL WIDTH CONTAINER - No Gutters, No Padding limits
    <Container maxWidth={false} disableGutters sx={{ py: 4, px: 4, bgcolor: '#f8fafc', minHeight: '100vh' }}>
      
      {/* Header Section */}
      <Box sx={{ mb: 5, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Box>
          <Typography variant="h4" fontWeight={800} sx={{ color: '#1E293B', mb: 1 }}>
            Dashboard Overview
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Here is what's happening with your tickets today.
          </Typography>
        </Box>
        
        {/* Optional: Date Pill */}
        <Chip 
          label={new Date().toLocaleDateString(undefined, { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })} 
          variant="outlined" 
          sx={{ borderRadius: 2, bgcolor: 'white', borderColor: 'divider' }}
        />
      </Box>

      {/* Metrics Grid */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {statCards.map((card, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <StatCard {...card} />
          </Grid>
        ))}
      </Grid>

      {/* Charts Section */}
      <Grid container spacing={3}>
        {/* Status Chart */}
        <Grid item xs={12} md={6}>
          <Paper 
            elevation={0}
            sx={{ 
              p: 4, 
              borderRadius: 4, 
              border: '1px solid',
              borderColor: 'divider',
              height: '100%',
              bgcolor: 'white'
            }}
          >
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
              <Typography variant="h6" fontWeight={700} sx={{ color: '#1E293B' }}>
                Ticket Status
              </Typography>
              <Chip label="Last 30 Days" size="small" sx={{ bgcolor: '#f1f5f9', fontWeight: 600 }} />
            </Box>
            
            <Box sx={{ height: 350, width: '100%' }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie
                    data={metrics.status_distribution}
                    dataKey="count"
                    nameKey="status"
                    cx="50%"
                    cy="50%"
                    innerRadius={80} // Thinner Donut
                    outerRadius={110}
                    paddingAngle={4}
                    cornerRadius={6}
                    stroke="none"
                  >
                    {metrics.status_distribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip content={<CustomTooltip />} />
                  <Legend 
                    verticalAlign="bottom" 
                    height={36} 
                    iconType="circle" 
                    iconSize={8}
                    wrapperStyle={{ paddingTop: '20px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </Box>
          </Paper>
        </Grid>

        {/* Priority Chart */}
        <Grid item xs={12} md={6}>
           <Paper 
            elevation={0}
            sx={{ 
              p: 4, 
              borderRadius: 4, 
              border: '1px solid',
              borderColor: 'divider',
              height: '100%',
              bgcolor: 'white'
            }}
          >
             <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
              <Typography variant="h6" fontWeight={700} sx={{ color: '#1E293B' }}>
                Priority Breakdown
              </Typography>
              <MoreVert sx={{ color: 'text.secondary', cursor: 'pointer' }} />
            </Box>

            <Box sx={{ height: 350, width: '100%' }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie
                    data={metrics.priority_distribution}
                    dataKey="count"
                    nameKey="priority"
                    cx="50%"
                    cy="50%"
                    innerRadius={80}
                    outerRadius={110}
                    paddingAngle={4}
                    cornerRadius={6}
                    stroke="none"
                  >
                    {metrics.priority_distribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip content={<CustomTooltip />} />
                  <Legend 
                    verticalAlign="bottom" 
                    height={36} 
                    iconType="circle" 
                    iconSize={8}
                    wrapperStyle={{ paddingTop: '20px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default TechnicianDashboard;