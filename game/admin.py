from django.contrib import admin
from .models import GameSession, GameAttempt, Achievement, UserAchievement

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    """Customized admin interface for GameSession"""
    
    
    list_display = [
        'id', 
        'user', 
        'difficulty', 
        'target_number',
        'attempts', 
        'max_attempts',
        'is_won', 
        'score',
        'created_at',
        'completed_at'
    ]
    
    list_filter = [
        'difficulty', 
        'is_won', 
        'created_at',
        'completed_at'
    ]
    
    search_fields = [
        'user__username', 
        'user__email',
        'id'
    ]
    
    readonly_fields = [
        'created_at', 
        'completed_at',
        'target_number'  #  To Prevent cheating!
    ]
    
    ordering = ['-created_at']
    
    list_per_page = 25
    
    fieldsets = (
        ('Game Information', {
            'fields': ('user', 'difficulty', 'target_number')
        }),
        ('Progress', {
            'fields': ('attempts', 'max_attempts', 'score', 'is_won')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'completed_at'),
            'classes': ('collapse',)  # Collapsible section
        }),
    )
    
    actions = ['mark_as_won']
    
    @admin.action(description='Mark selected games as won')
    def mark_as_won(self, request, queryset):
        updated = queryset.update(is_won=True)
        self.message_user(request, f'{updated} game(s) marked as won.')

@admin.register(GameAttempt)
class GameAttemptAdmin(admin.ModelAdmin):
    
    list_display = [
        'id',
        'session',
        'guess',
        'hint',
        'created_at',
        'get_user',
        'get_difficulty'
    ]
    
    list_filter = [
        'hint',
        'created_at',
        'session__difficulty'
    ]
    
    search_fields = [
        'session__user__username',
        'session__id',
        'guess'
    ]
    
    readonly_fields = [
        'session',
        'guess',
        'hint',
        'created_at'
    ]
    
    ordering = ['-created_at']
    
    list_per_page = 50
    
    @admin.display(description='User')
    def get_user(self, obj):
        return obj.session.user.username
    
    @admin.display(description='Difficulty')
    def get_difficulty(self, obj):
        return obj.session.difficulty.upper()
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = [
        'name',
        'achievement_type',
        'requirement',
        'threshold',
        'icon'
    ]
    
    list_filter = ['achievement_type']
    search_fields = ['name', 'requirement']
    readonly_fields = ['requirement']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'user',
        'achievement',
        'earned_at'
    ]
    
    list_filter = [
        'earned_at',
        'achievement__achievement_type'
    ]
    
    search_fields = [
        'user__username',
        'achievement__name'
    ]
    
    readonly_fields = [
        'user',
        'achievement',
        'earned_at'
    ]
    
    ordering = ['-earned_at']
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

