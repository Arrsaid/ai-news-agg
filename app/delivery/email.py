import smtplib
from email.message import EmailMessage

from app import config


def send_email(subject: str, html_body: str) -> None:
    message = EmailMessage()
    message["From"] = config.SMTP_USER
    message["To"] = config.EMAIL_TO
    message["Subject"] = subject
    message.set_content("Votre rapport IA est disponible. Activez l'affichage HTML pour le lire.")
    message.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(config.SMTP_USER, config.SMTP_PASSWORD)
        smtp.send_message(message)


if __name__ == "__main__":
    send_email("Test — Rapport IA", "<p>Ceci est un test d'envoi depuis <b>ai-news-agg</b>.</p>")
    print("Email envoyé.")
