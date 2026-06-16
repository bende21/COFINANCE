import ssl
from django.core.mail.backends.smtp import EmailBackend


class SSLEmailBackend(EmailBackend):
    """Backend SMTP avec contexte SSL permissif pour Windows/Python 3.14."""

    def open(self):
        if self.connection:
            return False
        import smtplib
        connection_params = {'local_hostname': None}
        if self.use_ssl:
            connection_params['context'] = ssl._create_unverified_context()
        try:
            self.connection = smtplib.SMTP_SSL(
                self.host, self.port, **connection_params
            )
            if self.username and self.password:
                self.connection.login(self.username, self.password)
            return True
        except OSError:
            if not self.fail_silently:
                raise
