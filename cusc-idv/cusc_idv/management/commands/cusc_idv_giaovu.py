"""Quan ly nhom Giao vu (nguoi duyet ho so CCCD).

  ./manage.py lms cusc_idv_giaovu list
  ./manage.py lms cusc_idv_giaovu add <username>
  ./manage.py lms cusc_idv_giaovu remove <username>
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError

from cusc_idv.permissions import reviewer_group_name


class Command(BaseCommand):
    help = "Them / bot / liet ke thanh vien nhom Giao vu duyet ho so CCCD"

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["list", "add", "remove"])
        parser.add_argument("username", nargs="?")

    def handle(self, *args, **opts):
        group, _ = Group.objects.get_or_create(name=reviewer_group_name())
        action, username = opts["action"], opts["username"]

        if action == "list":
            users = list(group.user_set.values_list("username", flat=True))
            self.stdout.write(f"Nhom '{group.name}': {', '.join(users) if users else '(chua co ai)'}")
            return

        if not username:
            raise CommandError("Can nhap ten dang nhap.")
        try:
            user = get_user_model().objects.get(username=username)
        except get_user_model().DoesNotExist as exc:
            raise CommandError(f"Khong tim thay tai khoan '{username}'.") from exc

        if action == "add":
            user.groups.add(group)
            self.stdout.write(f"Da them {username} vao nhom '{group.name}'.")
        else:
            user.groups.remove(group)
            self.stdout.write(f"Da bo {username} khoi nhom '{group.name}'.")
