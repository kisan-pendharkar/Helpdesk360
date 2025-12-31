import React, { useState } from 'react';
import { Box, Typography, Button, Fab } from '@mui/material';
import { Add } from '@mui/icons-material';
import TicketList from '../components/tickets/TicketList';
import TicketFilters from '../components/tickets/TicketFilters';
import CreateTicket from '../components/tickets/CreateTicket';

const TicketsPage = () => {
  const [createDialogOpen, setCreateDialogOpen] = useState(false);

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Tickets</Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setCreateDialogOpen(true)}
        >
          Create Ticket
        </Button>
      </Box>

      <TicketFilters />
      <TicketList />

      <CreateTicket
        open={createDialogOpen}
        onClose={() => setCreateDialogOpen(false)}
      />

      {/* Floating Action Button for mobile */}
      <Fab
        color="primary"
        sx={{
          position: 'fixed',
          bottom: 16,
          right: 16,
          display: { xs: 'flex', sm: 'none' },
        }}
        onClick={() => setCreateDialogOpen(true)}
      >
        <Add />
      </Fab>
    </Box>
  );
};

export default TicketsPage;
