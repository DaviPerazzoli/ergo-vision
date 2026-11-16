"""Notificação silenciosa do sistema no início de um alerta. Sem som."""

from __future__ import annotations

import platform
import shutil
import subprocess


def notify_alert(title: str, body: str) -> bool:
    """Tenta mostrar uma notificação. Retorna True se o comando rodou."""
    system = platform.system()
    try:
        if system == "Linux":
            return _notify_linux(title, body)
        if system == "Windows":
            return _notify_windows(title, body)
    except OSError:
        return False
    return False


def _notify_linux(title: str, body: str) -> bool:
    path = shutil.which("notify-send")
    if path is None:
        return False
    # suppress-sound: GNOME/KDE; se o hint for ignorado, ainda não pedimos áudio.
    result = subprocess.run(
        [
            path,
            "--urgency=normal",
            "--hint=string:suppress-sound:true",
            "--app-name=ErgoVision",
            title,
            body,
        ],
        check=False,
        capture_output=True,
        timeout=5,
    )
    return result.returncode == 0


def _notify_windows(title: str, body: str) -> bool:
    # Toast via PowerShell, áudio silenciado.
    safe_title = title.replace("'", "''")
    safe_body = body.replace("'", "''")
    script = f"""
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
$template = @"
<toast>
  <visual>
    <binding template="ToastGeneric">
      <text>{safe_title}</text>
      <text>{safe_body}</text>
    </binding>
  </visual>
  <audio silent="true"/>
</toast>
"@
$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
$xml.LoadXml($template)
$toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("ErgoVision").Show($toast)
"""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        check=False,
        capture_output=True,
        timeout=10,
    )
    return result.returncode == 0
