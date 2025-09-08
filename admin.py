
from django.contrib import admin
from .models import Subject, Volume, Article, LoginLog, UserProfile

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title','status','submitted_by','submitted_at','downloads')
    list_filter = ('status','subject','volume')

admin.site.register(Subject)
admin.site.register(Volume)
admin.site.register(LoginLog)
admin.site.register(UserProfile)
