import os
import smtplib
from email.message import EmailMessage


class EmailService:
    @staticmethod
    def send_locker_expiration_email(armario, days_before: int) -> bool:
        recipient = getattr(armario, "occupant_email", None)
        if not recipient:
            return False

        expiration = (
            armario.expiration_date.strftime("%d/%m/%Y")
            if armario.expiration_date
            else "data não informada"
        )
        subject = f"Aviso de vencimento do armário {armario.armario_number}"
        body = (
            f"Olá, {armario.occupant_name or 'aluno'}.\n\n"
            f"O aluguel do armário {armario.armario_number} vence em {days_before} "
            f"{'dia' if days_before == 1 else 'dias'}, na data {expiration}.\n"
            "Procure a AAPM para renovar ou regularizar a locação.\n\n"
            "AAPM SENAI Francisco Matarazzo"
        )
        return EmailService.send_email(recipient, subject, body)

    @staticmethod
    def send_email(recipient: str, subject: str, body: str) -> bool:
        smtp_host = os.getenv("SMTP_HOST")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER")
        smtp_password = os.getenv("SMTP_PASSWORD")
        smtp_from = os.getenv("SMTP_FROM", smtp_user or "noreply@aapm.local")
        use_tls = os.getenv("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes", "sim"}

        if not smtp_host:
            print(f"[email skipped] SMTP_HOST não configurado. Destinatário={recipient}; Assunto={subject}")
            return False

        message = EmailMessage()
        message["From"] = smtp_from
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)

        try:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                if use_tls:
                    server.starttls()
                if smtp_user and smtp_password:
                    server.login(smtp_user, smtp_password)
                server.send_message(message)
            return True
        except Exception as exc:
            print(f"[email error] Falha ao enviar e-mail para {recipient}: {exc}")
            return False
