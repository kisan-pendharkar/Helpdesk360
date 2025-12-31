import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

from config import settings

logger = logging.getLogger(__name__)

class EmailService:
    
    @staticmethod
    def send_email(to_address: str, subject: str, body: str, is_html: bool = True):
        """Send email via SMTP"""
        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = settings.SMTP_FROM_EMAIL
            msg['To'] = to_address
            msg['Subject'] = subject
            
            # Attach body
            mime_type = 'html' if is_html else 'plain'
            msg.attach(MIMEText(body, mime_type))
            
            # Send email
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                if settings.SMTP_USER and settings.SMTP_PASSWORD:
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Email sent to {to_address}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    @staticmethod
    def send_ticket_created_email(ticket, user_email: str):
        """Send email when ticket is created"""
        subject = f"Ticket Created - {ticket.ticket_number}"
        body = f"""
        <html>
            <body>
                <h2>Your support ticket has been created</h2>
                <p><strong>Ticket Number:</strong> {ticket.ticket_number}</p>
                <p><strong>Title:</strong> {ticket.title}</p>
                <p><strong>Priority:</strong> {ticket.priority.value}</p>
                <p><strong>Status:</strong> {ticket.status.value}</p>
                <br>
                <p>We will respond to your request as soon as possible.</p>
                <p>Best regards,<br>HelpDesk360 Support Team</p>
            </body>
        </html>
        """
        return EmailService.send_email(user_email, subject, body)
    
    @staticmethod
    def send_ticket_assigned_email(ticket, technician_email: str):
        """Send email when ticket is assigned"""
        subject = f"Ticket Assigned - {ticket.ticket_number}"
        body = f"""
        <html>
            <body>
                <h2>A ticket has been assigned to you</h2>
                <p><strong>Ticket Number:</strong> {ticket.ticket_number}</p>
                <p><strong>Title:</strong> {ticket.title}</p>
                <p><strong>Priority:</strong> {ticket.priority.value}</p>
                <p><strong>SLA Due:</strong> {ticket.sla_due_date.strftime('%Y-%m-%d %H:%M') if ticket.sla_due_date else 'N/A'}</p>
                <br>
                <p>Please review and take action on this ticket.</p>
                <p>Best regards,<br>HelpDesk360 System</p>
            </body>
        </html>
        """
        return EmailService.send_email(technician_email, subject, body)
    
    @staticmethod
    def send_ticket_resolved_email(ticket, user_email: str):
        """Send email when ticket is resolved"""
        subject = f"Ticket Resolved - {ticket.ticket_number}"
        body = f"""
        <html>
            <body>
                <h2>Your ticket has been resolved</h2>
                <p><strong>Ticket Number:</strong> {ticket.ticket_number}</p>
                <p><strong>Title:</strong> {ticket.title}</p>
                <p><strong>Resolution Notes:</strong></p>
                <p>{ticket.resolution_notes or 'No notes provided'}</p>
                <br>
                <p>If you're satisfied with the resolution, the ticket will be automatically closed.</p>
                <p>If you need further assistance, please reply to this email.</p>
                <p>Best regards,<br>HelpDesk360 Support Team</p>
            </body>
        </html>
        """
        return EmailService.send_email(user_email, subject, body)
