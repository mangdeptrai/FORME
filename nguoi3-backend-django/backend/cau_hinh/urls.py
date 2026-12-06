from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [path("", include("bansi.urls"))]

if settings.DEBUG and settings.BANSI_FRONTEND_DIR:
    def giao_dien(request, path=""):
        return serve(request, path or "index.html", document_root=settings.BANSI_FRONTEND_DIR)

    urlpatterns += [re_path(r"^(?P<path>.*)$", giao_dien)]
