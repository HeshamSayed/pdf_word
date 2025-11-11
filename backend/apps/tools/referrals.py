"""
Referral and Affiliate Program
Users can earn credits or commissions by referring others
"""

from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class ReferralCode(models.Model):
    """Unique referral codes for users"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='referral_code')
    code = models.CharField(max_length=20, unique=True, db_index=True)

    # Stats
    total_referrals = models.IntegerField(default=0)
    successful_conversions = models.IntegerField(default=0)  # Referrals who actually converted to PRO
    total_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'referral_codes'

    def __str__(self):
        return f"{self.user.email} - {self.code}"

    @staticmethod
    def generate_code(user):
        """Generate a unique referral code"""
        # Use username + random string
        base = user.username[:6].upper()
        random_part = uuid.uuid4().hex[:4].upper()
        return f"{base}{random_part}"


class Referral(models.Model):
    """Track referrals"""

    referrer = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='referrals_made'
    )
    referred = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='referred_by_user'
    )
    code_used = models.CharField(max_length=20)

    # Conversion tracking
    has_signed_up = models.BooleanField(default=True)  # Always true when created
    has_converted_to_pro = models.BooleanField(default=False)
    conversion_date = models.DateTimeField(null=True, blank=True)

    # Rewards
    reward_type = models.CharField(
        max_length=20,
        choices=[
            ('CREDIT', 'Free Credits'),
            ('COMMISSION', 'Cash Commission'),
            ('DISCOUNT', 'Discount Code'),
        ],
        default='CREDIT'
    )
    reward_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reward_claimed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'referrals'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['referrer', '-created_at']),
            models.Index(fields=['referred']),
        ]

    def __str__(self):
        return f"{self.referrer.email} → {self.referred.email}"

    def mark_as_converted(self):
        """Mark referral as converted to PRO"""
        if not self.has_converted_to_pro:
            self.has_converted_to_pro = True
            self.conversion_date = timezone.now()

            # Calculate reward (e.g., $2 per PRO conversion or 1 month free)
            if self.reward_type == 'COMMISSION':
                self.reward_amount = 2.00  # $2 commission
            elif self.reward_type == 'CREDIT':
                self.reward_amount = 9.99  # 1 month free

            self.save()

            # Update referrer's code stats
            code = ReferralCode.objects.get(user=self.referrer, code=self.code_used)
            code.successful_conversions += 1
            code.total_earnings += self.reward_amount
            code.save()


class AffiliateLink(models.Model):
    """Custom affiliate links with tracking"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='affiliate_links')
    slug = models.CharField(max_length=50, unique=True)

    # Target URL parameters
    landing_page = models.CharField(
        max_length=50,
        choices=[
            ('home', 'Home Page'),
            ('pricing', 'Pricing Page'),
            ('tool', 'Specific Tool'),
        ],
        default='home'
    )
    tool_id = models.CharField(max_length=50, blank=True, null=True)

    # Tracking
    clicks = models.IntegerField(default=0)
    signups = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'affiliate_links'

    def __str__(self):
        return f"{self.user.email} - /{self.slug}"

    @property
    def conversion_rate(self):
        """Calculate conversion rate"""
        if self.clicks == 0:
            return 0
        return (self.conversions / self.clicks) * 100

    def track_click(self):
        """Increment click counter"""
        self.clicks += 1
        self.save(update_fields=['clicks'])

    def track_signup(self):
        """Increment signup counter"""
        self.signups += 1
        self.save(update_fields=['signups'])

    def track_conversion(self):
        """Increment conversion counter"""
        self.conversions += 1
        self.save(update_fields=['conversions'])


from django.utils import timezone
