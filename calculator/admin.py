from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile, Project, Client, Calculation

# Инлайн для профиля внутри пользователя
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Профиль'

# Расширяем стандартный UserAdmin, добавляя ProfileInline
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_subscription_status')
    
    def get_subscription_status(self, obj):
        return obj.profile.subscription_status
    get_subscription_status.short_description = 'Статус подписки'
    get_subscription_status.admin_order_field = 'profile__subscription_status'

# Перерегистрируем модель User с новым UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'subscription_status', 'subscription_end_date')
    list_filter = ('subscription_status',)
    search_fields = ('user__username', 'user__email')

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    list_filter = ('user',)
    search_fields = ('name',)

class CalculationInline(admin.TabularInline):
    model = Calculation
    extra = 0
    readonly_fields = ('profit_before_tax', 'tax_amount', 'profit_after_tax')
    fields = ('date', 'revenue', 'expenses', 'tax_rate', 'profit_before_tax', 'tax_amount', 'profit_after_tax')
    can_delete = False
    show_change_link = True

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'project', 'email', 'phone', 'created_at')
    list_filter = ('project',)
    search_fields = ('name', 'email', 'phone')
    inlines = [CalculationInline]
    fieldsets = (
        ('Основная информация', {
            'fields': ('project', 'name', 'email', 'phone', 'address', 'tax_number')
        }),
        ('Дополнительные поля (JSON)', {
            'fields': ('custom_data',),
            'classes': ('wide',),
            'description': 'Можно хранить любые дополнительные данные в формате JSON'
        }),
        ('Примечания', {
            'fields': ('notes',)
        }),
    )

@admin.register(Calculation)
class CalculationAdmin(admin.ModelAdmin):
    list_display = ('client', 'date', 'revenue', 'expenses', 'tax_rate', 'profit_before_tax', 'tax_amount', 'profit_after_tax')
    list_filter = ('date', 'client__project')
    search_fields = ('client__name',)
    readonly_fields = ('profit_before_tax', 'tax_amount', 'profit_after_tax')
    fieldsets = (
        ('Клиент и дата', {
            'fields': ('client', 'date')
        }),
        ('Исходные данные', {
            'fields': ('revenue', 'expenses', 'tax_rate')
        }),
        ('Результаты (вычисляются автоматически)', {
            'fields': ('profit_before_tax', 'tax_amount', 'profit_after_tax')
        }),
    )