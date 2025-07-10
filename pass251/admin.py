from django.contrib import admin
from pass251.models import User, Config, Transaction, Applicant, WhiteList




# Register your models here.
admin.site.register(User)
admin.site.register(Config)
admin.site.register(Transaction)
admin.site.register(Applicant)
admin.site.register(WhiteList)

admin.site.site_header = "Pass251 Admin"
admin.site.site_title = "Pass251 Admin Portal"
admin.site.index_title = "Welcome to Pass251 Admin Dashboard"