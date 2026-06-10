"""Threat intelligence models."""
import uuid
from django.db import models
from django.conf import settings


class Tag(models.Model):
    """Label for categorizing threat intelligence."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, verbose_name="标签名称")
    color = models.CharField(max_length=7, default="#1677ff", verbose_name="颜色")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        db_table = "threat_tag"
        verbose_name = "标签"
        verbose_name_plural = "标签"

    def __str__(self):
        return self.name


class IOC(models.Model):
    """Indicators of Compromise."""

    IOC_TYPE_CHOICES = [
        ("ip", "IP地址"),
        ("domain", "域名"),
        ("url", "URL"),
        ("hash_md5", "MD5"),
        ("hash_sha256", "SHA256"),
        ("email", "邮箱"),
        ("file", "文件名"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ioc_type = models.CharField(max_length=20, choices=IOC_TYPE_CHOICES, verbose_name="IOC类型")
    value = models.CharField(max_length=500, verbose_name="IOC值")
    description = models.TextField(blank=True, verbose_name="描述")
    confidence = models.IntegerField(default=50, verbose_name="置信度")
    first_seen = models.DateTimeField(auto_now_add=True, verbose_name="首次发现")
    last_seen = models.DateTimeField(auto_now=True, verbose_name="最近发现")
    is_active = models.BooleanField(default=True, verbose_name="是否活跃")

    class Meta:
        db_table = "threat_ioc"
        verbose_name = "威胁指标"
        verbose_name_plural = "威胁指标"
        unique_together = [("ioc_type", "value")]
        indexes = [
            models.Index(fields=["ioc_type", "value"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"[{self.get_ioc_type_display()}] {self.value}"


class ThreatIntel(models.Model):
    """Core threat intelligence entity."""

    THREAT_TYPE_CHOICES = [
        ("malware", "恶意软件"),
        ("phishing", "钓鱼攻击"),
        ("apt", "APT攻击"),
        ("ransomware", "勒索软件"),
        ("ddos", "DDoS攻击"),
        ("vulnerability", "漏洞利用"),
        ("social_engineering", "社会工程学"),
        ("other", "其他"),
    ]

    SEVERITY_CHOICES = [
        ("critical", "严重"),
        ("high", "高危"),
        ("medium", "中危"),
        ("low", "低危"),
    ]

    STATUS_CHOICES = [
        ("new", "新增"),
        ("investigation", "调查中"),
        ("confirmed", "已确认"),
        ("false_positive", "误报"),
        ("closed", "已关闭"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=500, verbose_name="标题")
    description = models.TextField(blank=True, verbose_name="描述")
    threat_type = models.CharField(
        max_length=30, choices=THREAT_TYPE_CHOICES, verbose_name="威胁类型"
    )
    severity = models.CharField(
        max_length=10, choices=SEVERITY_CHOICES, verbose_name="严重级别"
    )
    source = models.CharField(max_length=200, verbose_name="来源")
    source_url = models.URLField(max_length=1000, blank=True, verbose_name="来源链接")
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="new", verbose_name="状态"
    )
    affected_systems = models.JSONField(default=list, blank=True, verbose_name="受影响系统")
    tags = models.ManyToManyField(Tag, blank=True, verbose_name="标签")
    iocs = models.ManyToManyField(
        IOC, blank=True, related_name="threats", verbose_name="IOC列表"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_threats",
        verbose_name="创建人",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_threats",
        verbose_name="更新人",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    closed_at = models.DateTimeField(null=True, blank=True, verbose_name="关闭时间")

    class Meta:
        db_table = "threat_intel"
        verbose_name = "威胁情报"
        verbose_name_plural = "威胁情报"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["severity", "created_at"]),
            models.Index(fields=["threat_type"]),
            models.Index(fields=["source"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return self.title


class ThreatIntelRelation(models.Model):
    """Relation between threat intelligence records."""

    RELATION_CHOICES = [
        ("similar", "相似"),
        ("derived_from", "衍生自"),
        ("related_to", "相关"),
        ("blocked_by", "被阻断"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_intel = models.ForeignKey(
        ThreatIntel, on_delete=models.CASCADE, related_name="source_relations"
    )
    target_intel = models.ForeignKey(
        ThreatIntel, on_delete=models.CASCADE, related_name="target_relations"
    )
    relation_type = models.CharField(
        max_length=20, choices=RELATION_CHOICES, verbose_name="关联类型"
    )
    description = models.TextField(blank=True, verbose_name="关联描述")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        db_table = "threat_relation"
        verbose_name = "情报关联"
        verbose_name_plural = "情报关联"

    def __str__(self):
        return f"{self.source_intel} - {self.relation_type} - {self.target_intel}"
