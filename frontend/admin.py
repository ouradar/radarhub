from django.contrib import admin

# Register your models here.
from .models import Day, Sweep, Visitor

admin.site.register(Day)
admin.site.register(Sweep)
admin.site.register(Visitor)
