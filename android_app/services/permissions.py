from kivy.utils import platform


def request_android_permissions():
    if platform != "android":
        return

    from android.permissions import Permission, request_permissions

    request_permissions(
        [
            Permission.CAMERA,
            Permission.READ_EXTERNAL_STORAGE,
            Permission.WRITE_EXTERNAL_STORAGE,
        ]
    )
