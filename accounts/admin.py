from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Max, Count
from .models import UserProfile
from game.models import GameSession,GameAttempt

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Enhanced admin interface for UserProfile with stats and avatar preview"""
    
    list_display = [
        'user',
        'get_avatar_preview',
        'total_games',
        'total_wins',
        'get_win_rate',
        'total_points',
        'best_score'
    ]
    
    list_filter = [
        'created_at',
        'updated_at'
    ]
    
    search_fields = [
        'user__username',
        'user__email',
        'user__first_name',
        'user__last_name',
        'bio'
    ]
    
    readonly_fields = [
        'total_games',
        'total_wins',
        'total_points',
        'best_score',
        'created_at',
        'updated_at',
        'get_win_rate',
        'get_average_score',
        'get_avatar_preview_large'
    ]
    
    ordering = ['-total_points', '-total_wins']
    
    list_per_page = 25
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'bio')
        }),
        ('Avatar', {
            'fields': ('avatar', 'get_avatar_preview_large')
        }),
        ('Game Statistics', {
            'fields': (
                'total_games',
                'total_wins',
                'get_win_rate',
                'total_points',
                'get_average_score',
                'best_score'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # Custom display methods
    @admin.display(description='Avatar', ordering='user__username')
    def get_avatar_preview(self, obj):
        """Show small avatar preview in list view"""
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover; border: 2px solid #e5e7eb;" />',
                obj.avatar.url
            )
        return format_html(
            '<div style="width: 40px; height: 40px; border-radius: 50%; background: #3b82f6; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 0.875rem;">{}</div>',
            obj.user.username[:2].upper()
        )
    
    @admin.display(description='Avatar Preview')
    def get_avatar_preview_large(self, obj):
        """Show large avatar preview in detail view"""
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 150px; height: 150px; border-radius: 50%; object-fit: cover; border: 3px solid #e5e7eb;" />',
                obj.avatar.url
            )
        return format_html(
            '<div style="width: 150px; height: 150px; border-radius: 50%; background: #3b82f6; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 3rem;">{}</div>',
            obj.user.username[:2].upper()
        )
    
    @admin.display(description='Win Rate', ordering='total_wins')
    def get_win_rate(self, obj):
        """Display win rate with color coding"""
        win_rate = obj.win_rate
        if win_rate >= 70:
            color = '#10b981'  # Green
        elif win_rate >= 50:
            color = '#f59e0b'  # Orange
        else:
            color = '#ef4444'  # Red
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}%</span>',
            color,
            win_rate
        )
    
    @admin.display(description='Avg Score')
    def get_average_score(self, obj):
        """Display average score per game"""
        return format_html(
            '<span style="font-weight: bold; color: #6366f1;">{}</span>',
            obj.average_score
        )
    
    # Custom actions
    actions = ['recalculate_stats', 'reset_stats']
    
    @admin.action(description='Recalculate statistics for selected profiles')
    def recalculate_stats(self, request, queryset):
        """Manually recalculate stats for selected profiles"""
        updated_count = 0
        for profile in queryset:
            completed_games = GameSession.objects.filter(
                user=profile.user,
                completed_at__isnull=False
            )
            
            profile.total_games = completed_games.count()
            profile.total_wins = completed_games.filter(is_won=True).count()
            profile.total_points = completed_games.aggregate(
                total=Sum('score')
            )['total'] or 0
            profile.best_score = completed_games.aggregate(
                best=Max('score')
            )['best'] or 0
            profile.save()
            
            updated_count += 1
        
        self.message_user(
            request,
            f'Successfully recalculated stats for {updated_count} profile(s).',
            level='success'
        )
    
    @admin.action(description='Reset statistics to zero')
    def reset_stats(self, request, queryset):
        """Reset all statistics to zero for selected profiles"""
        updated = queryset.update(
            total_games=0,
            total_wins=0,
            total_points=0,
            best_score=0
        )
        self.message_user(
            request,
            f'Successfully reset stats for {updated} profile(s).',
            level='warning'
        )
    
    # Prevent deletion of profiles through admin (except superusers)
    def has_delete_permission(self, request, obj=None):
        """Only superusers can delete profiles"""
        return request.user.is_superuser


# ============================================================================
# GAME SESSION ADMIN
# ============================================================================

class GameAttemptInline(admin.TabularInline):
    """Display attempts inline within GameSession admin"""
    model = GameAttempt
    extra = 0
    readonly_fields = ['guess', 'hint', 'created_at']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False
