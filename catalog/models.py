from django.db import models
from django.db.models.signals import m2m_changed, pre_save
from django.dispatch import receiver
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.contrib.admin.models import LogEntry
from django.utils import timezone
from .utils import convert_image_to_webp, translate_text


class MainCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    name_ar = models.CharField(max_length=100, blank=True, null=True)
    name_hi = models.CharField(max_length=100, blank=True, null=True)
    name_es = models.CharField(max_length=100, blank=True, null=True)
    name_pt = models.CharField(max_length=100, blank=True, null=True)
    name_fr = models.CharField(max_length=100, blank=True, null=True)
    name_ru = models.CharField(max_length=100, blank=True, null=True)
    slug = models.SlugField(unique=True, blank=True)
    order = models.DecimalField(max_digits=5, decimal_places=3, default=0.000, db_index=True)
    active = models.BooleanField(default=True, db_index=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.name_hi and self.name:
            self.name_hi = translate_text(self.name, target_lang="hi")[:100]
        if not self.name_es and self.name:
            self.name_es = translate_text(self.name, target_lang="es")[:100]
        if not self.name_pt and self.name:
            self.name_pt = translate_text(self.name, target_lang="pt")[:100]
        if not self.name_fr and self.name:
            self.name_fr = translate_text(self.name, target_lang="fr")[:100]
        if not self.name_ru and self.name:
            self.name_ru = translate_text(self.name, target_lang="ru")[:100]
        if not self.name_ar and self.name:
            self.name_ar = translate_text(self.name, target_lang="ar")[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["order", "name"]
class Category(models.Model):
    main_category = models.ForeignKey(
        MainCategory,
        related_name="categories",
        on_delete=models.CASCADE,
        null=True,        # ✅ TEMP
        blank=True,       # ✅ TEMP
        db_index=True
    )
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True, null=True)
    name_hi = models.CharField(max_length=100, blank=True, null=True)
    name_es = models.CharField(max_length=100, blank=True, null=True)
    name_pt = models.CharField(max_length=100, blank=True, null=True)
    name_fr = models.CharField(max_length=100, blank=True, null=True)
    name_ru = models.CharField(max_length=100, blank=True, null=True)
    slug = models.SlugField(unique=True, blank=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True, help_text="Recommended size: 400x400px (1:1 aspect ratio). Transparent PNG preferred.")
    show_in_home=models.BooleanField(default=False, db_index=True)
    show_in_explore_home=models.BooleanField(default=False, db_index=True)
    show_in_footer=models.BooleanField(default=False, db_index=True)
    # ✅ for Cables & Wires / Gaming
    flatten_in_menu = models.BooleanField(default=False, db_index=True)
    active = models.BooleanField(default=True, db_index=True)
    order=models.DecimalField(max_digits=5,decimal_places=3,default=0.000, db_index=True)
    homepage_order=models.DecimalField(max_digits=5,decimal_places=3,default=10.000,db_index=True)

    # SEO Fields
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    meta_image = models.ImageField(upload_to='categories/seo/', blank=True, null=True, help_text="Recommended size: 2400x1260px (Social media sharing).")
    meta_keywords = models.TextField(blank=True, help_text="Comma separated keywords")
    canonical_url = models.URLField(blank=True, null=True, help_text="Canonical URL for this category page")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.name_hi and self.name:
            self.name_hi = translate_text(self.name, target_lang="hi")[:100]
        if not self.name_es and self.name:
            self.name_es = translate_text(self.name, target_lang="es")[:100]
        if not self.name_pt and self.name:
            self.name_pt = translate_text(self.name, target_lang="pt")[:100]
        if not self.name_fr and self.name:
            self.name_fr = translate_text(self.name, target_lang="fr")[:100]
        if not self.name_ru and self.name:
            self.name_ru = translate_text(self.name, target_lang="ru")[:100]
        if not self.name_ar and self.name:
            self.name_ar = translate_text(self.name, target_lang="ar")[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'

class SubCategory(models.Model):
    category = models.ForeignKey(Category, related_name='subcategories', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True, null=True)
    name_hi = models.CharField(max_length=100, blank=True, null=True)
    name_es = models.CharField(max_length=100, blank=True, null=True)
    name_pt = models.CharField(max_length=100, blank=True, null=True)
    name_fr = models.CharField(max_length=100, blank=True, null=True)
    name_ru = models.CharField(max_length=100, blank=True, null=True)
    slug = models.SlugField(unique=True, blank=True)
    image = models.ImageField(upload_to='subcategories/', blank=True, null=True, help_text="Recommended size: 400x400px (1:1 aspect ratio).")
    active = models.BooleanField(default=True, db_index=True)
    order=models.DecimalField(max_digits=5,decimal_places=3,default=0.000, db_index=True)
    multi_expand=models.BooleanField(default=False)

    # SEO Fields
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    meta_image = models.ImageField(upload_to='subcategories/seo/', blank=True, null=True, help_text="Recommended size: 2400x1260px (Social media sharing).")
    meta_keywords = models.TextField(blank=True, help_text="Comma separated keywords")
    canonical_url = models.URLField(blank=True, null=True, help_text="Canonical URL for this subcategory page")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.name_hi and self.name:
            self.name_hi = translate_text(self.name, target_lang="hi")[:100]
        if not self.name_es and self.name:
            self.name_es = translate_text(self.name, target_lang="es")[:100]
        if not self.name_pt and self.name:
            self.name_pt = translate_text(self.name, target_lang="pt")[:100]
        if not self.name_fr and self.name:
            self.name_fr = translate_text(self.name, target_lang="fr")[:100]
        if not self.name_ru and self.name:
            self.name_ru = translate_text(self.name, target_lang="ru")[:100]
        if not self.name_ar and self.name:
            self.name_ar = translate_text(self.name, target_lang="ar")[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.category.name} - {self.name}'

    class Meta:
        verbose_name_plural = 'Sub Categories'

class Product(models.Model):
    subcategory = models.ForeignKey(SubCategory, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=100, help_text='Model Name, e.g., SH 380R',db_index=True)
    title = models.CharField(max_length=255, help_text='Full Title, e.g., 360 Rotate Wall Mount...',db_index=True)
    title_ar = models.CharField(max_length=255, blank=True, null=True, help_text='Arabic Full Title', db_index=True)
    title_hi = models.CharField(max_length=255, blank=True, null=True, help_text='Hindi Full Title', db_index=True)
    title_es = models.CharField(max_length=255, blank=True, null=True, help_text='Spanish Full Title', db_index=True)
    title_pt = models.CharField(max_length=255, blank=True, null=True, help_text='Portuguese Full Title', db_index=True)
    title_fr = models.CharField(max_length=255, blank=True, null=True, help_text='French Full Title', db_index=True)
    title_ru = models.CharField(max_length=255, blank=True, null=True, help_text='Russian Full Title', db_index=True)
    slug = models.SlugField(unique=True, blank=True)
    slug_path = models.CharField(max_length=500,blank=True,null=True,unique=True)
    
    short_description = models.CharField(max_length=255, blank=True, null=True)
    short_description_ar = models.CharField(max_length=255, blank=True, null=True)
    short_description_hi = models.CharField(max_length=255, blank=True, null=True)
    short_description_es = models.CharField(max_length=255, blank=True, null=True)
    short_description_pt = models.CharField(max_length=255, blank=True, null=True)
    short_description_fr = models.CharField(max_length=255, blank=True, null=True)
    short_description_ru = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(help_text='Full product description')
    description_ar = models.TextField(blank=True, null=True, help_text='Arabic Full product description')
    description_hi = models.TextField(blank=True, null=True, help_text='Hindi Full product description')
    description_es = models.TextField(blank=True, null=True, help_text='Spanish Full product description')
    description_pt = models.TextField(blank=True, null=True, help_text='Portuguese Full product description')
    description_fr = models.TextField(blank=True, null=True, help_text='French Full product description')
    description_ru = models.TextField(blank=True, null=True, help_text='Russian Full product description')
    
    main_image = models.ImageField(upload_to='products/main/',max_length=500, help_text="Recommended size: 1600x1600px (1:1 aspect ratio). Transparent PNG preferred for listing consistency.")
    main_image_alt = models.CharField(max_length=255, blank=True, null=True, help_text="Alt text for SEO")
    drawing_image = models.ImageField(upload_to='products/drawings/',max_length=500, blank=True, null=True, help_text="Recommended size: 1200x800px or similar (Landscape/Technical drawing).")
    drawing_image_alt = models.CharField(max_length=255, blank=True, null=True, help_text="Alt text for SEO")
    
    box_3d_image = models.ImageField(upload_to='products/3dboxes/', max_length=500, blank=True, null=True, help_text="Recommended size: 1200x800px or similar.")
    box_3d_image_alt = models.CharField(max_length=255, blank=True, null=True, help_text="Alt text for SEO")
    
    video_url = models.URLField(blank=True, null=True, help_text='Installation Video URL')
    product_video_url = models.URLField(blank=True, null=True, help_text='Product Video URL')
    
    tags = models.TextField(blank=True, help_text='Comma separated tags, e.g. Tag1, Tag2')
    tags_ar = models.TextField(blank=True, null=True, help_text='Arabic comma separated tags')
    tags_hi = models.TextField(blank=True, null=True, help_text='Hindi comma separated tags')
    tags_es = models.TextField(blank=True, null=True, help_text='Spanish comma separated tags')
    tags_pt = models.TextField(blank=True, null=True, help_text='Portuguese comma separated tags')
    tags_fr = models.TextField(blank=True, null=True, help_text='French comma separated tags')
    tags_ru = models.TextField(blank=True, null=True, help_text='Russian comma separated tags')

    # New fields
    datasheet = models.FileField(upload_to='products/datasheets/',max_length=500, blank=True, null=True)
    show_in_home = models.BooleanField(default=False,db_index=True)
    similar_products = models.ManyToManyField('self', blank=True, symmetrical=False, related_name='similar_to')
    show_cbm_calculator = models.BooleanField(default=False)
    show_economic=models.BooleanField(default=False)    
    
    # CBM Calculator Fields
    units_per_carton = models.IntegerField(blank=True, null=True, help_text='Units per Carton')
    carton_length_cm = models.FloatField(blank=True, null=True, help_text='Carton Length in cm')
    carton_width_cm = models.FloatField(blank=True, null=True, help_text='Carton Width in cm')
    carton_height_cm = models.FloatField(blank=True, null=True, help_text='Carton Height in cm')
    gross_weight_per_carton_kg = models.FloatField(blank=True, null=True, help_text='Gross Weight per Carton in Kg')
    net_weight_per_carton_kg = models.FloatField(blank=True, null=True, help_text='Net Weight per Carton in Kg')

    # ARM_CHOICES = [
    #     ('single', 'Single Arm'),
    #     ('double', 'Double Arm'),
    #     ('triple', 'Triple Arm'),
    #     ('four', 'Quad Arm'),
    #     ('five','Five Arm'),
    #     ('six', 'Six Arm'),
    # ]
    # arm = models.CharField(max_length=10, choices=ARM_CHOICES, blank=True, null=True, db_index=True)
    arm_fk=models.ForeignKey('Arm',models.SET_NULL,null=True,blank=True,verbose_name="arm")

    active = models.BooleanField(default=True,db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    order=models.DecimalField(max_digits=5,decimal_places=3,default=0.000,db_index=True)

    def generate_slug_path(self):
        if not self.slug:
            self.slug = slugify(self.name)
        if (not self.slug_path or self.slug_path.count('/') < 2) and self.subcategory_id:
            try:
                subcat = self.subcategory
                cat_slug = subcat.category.slug if subcat and subcat.category else ""
                sub_slug = subcat.slug if subcat else ""
                parts = [cat_slug, sub_slug, self.slug]
                self.slug_path = "/".join([p for p in parts if p])
            except Exception:
                pass

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        # 1. Auto-translate to Hindi if fields are empty
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang="hi")[:255]
        if not self.short_description_hi and self.short_description:
            self.short_description_hi = translate_text(self.short_description, target_lang="hi")[:255]
        if not self.description_hi and self.description:
            self.description_hi = translate_text(self.description, target_lang="hi")
        if hasattr(self, "tags_hi") and not self.tags_hi and getattr(self, "tags", None):
            tag_items = [t.strip() for t in self.tags.split(',') if t.strip()]
            self.tags_hi = ", ".join([translate_text(t, target_lang="hi") for t in tag_items])

        # 2. Auto-translate to Spanish if fields are empty
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang="es")[:255]
        if not self.short_description_es and self.short_description:
            self.short_description_es = translate_text(self.short_description, target_lang="es")[:255]
        if not self.description_es and self.description:
            self.description_es = translate_text(self.description, target_lang="es")
        if hasattr(self, "tags_es") and not self.tags_es and getattr(self, "tags", None):
            tag_items = [t.strip() for t in self.tags.split(',') if t.strip()]
            self.tags_es = ", ".join([translate_text(t, target_lang="es") for t in tag_items])

        # 3. Auto-translate to Portuguese if fields are empty
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang="pt")[:255]
        if not self.short_description_pt and self.short_description:
            self.short_description_pt = translate_text(self.short_description, target_lang="pt")[:255]
        if not self.description_pt and self.description:
            self.description_pt = translate_text(self.description, target_lang="pt")
        if hasattr(self, "tags_pt") and not self.tags_pt and getattr(self, "tags", None):
            tag_items = [t.strip() for t in self.tags.split(',') if t.strip()]
            self.tags_pt = ", ".join([translate_text(t, target_lang="pt") for t in tag_items])

        # 4. Auto-translate to French if fields are empty
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang="fr")[:255]
        if not self.short_description_fr and self.short_description:
            self.short_description_fr = translate_text(self.short_description, target_lang="fr")[:255]
        if not self.description_fr and self.description:
            self.description_fr = translate_text(self.description, target_lang="fr")
        if hasattr(self, "tags_fr") and not self.tags_fr and getattr(self, "tags", None):
            tag_items = [t.strip() for t in self.tags.split(',') if t.strip()]
            self.tags_fr = ", ".join([translate_text(t, target_lang="fr") for t in tag_items])

        # 5. Auto-translate to Arabic if fields are empty
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang="ar")[:255]
        if not self.short_description_ar and self.short_description:
            self.short_description_ar = translate_text(self.short_description, target_lang="ar")[:255]
        if not self.description_ar and self.description:
            self.description_ar = translate_text(self.description, target_lang="ar")

        # 6. Auto-translate to Russian if fields are empty
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang="ru")[:255]
        if not self.short_description_ru and self.short_description:
            self.short_description_ru = translate_text(self.short_description, target_lang="ru")[:255]
        if not self.description_ru and self.description:
            self.description_ru = translate_text(self.description, target_lang="ru")
        if hasattr(self, "tags_ru") and not self.tags_ru and getattr(self, "tags", None):
            tag_items = [t.strip() for t in self.tags.split(',') if t.strip()]
            self.tags_ru = ", ".join([translate_text(t, target_lang="ru") for t in tag_items])

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['order']
        indexes = [
            # CRITICAL OPTIMIZATION
            # Used in: SubCategorySerializer.get_products_count
            # Line: obj.products.filter(active=True).count()
            # Why: This lets the DB count active products for a subcategory instantly.
            models.Index(fields=['subcategory', 'active']),
        ]

class Arm(models.Model):
    name=models.CharField(max_length=50,null=True,blank=True,unique=True)
    name_ar=models.CharField(max_length=50,null=True,blank=True)
    name_ru=models.CharField(max_length=50,null=True,blank=True)
    order=models.DecimalField(max_digits=5,decimal_places=3,default=0.000)
    active=models.BooleanField(default=True)
    show_in_articulating=models.BooleanField(default=True)
    show_in_ergonomic=models.BooleanField(default=True)
    slug=models.SlugField(unique=True,blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.name_ar and self.name:
            self.name_ar = translate_text(self.name, target_lang="ar")[:50]
        if not self.name_ru and self.name:
            self.name_ru = translate_text(self.name, target_lang="ru")[:50]
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name

class Feature(models.Model):
    title=models.CharField(max_length=100)
    title_ar=models.CharField(max_length=100, null=True, blank=True)
    title_hi=models.CharField(max_length=100, null=True, blank=True)
    title_es=models.CharField(max_length=100, null=True, blank=True)
    title_pt=models.CharField(max_length=100, null=True, blank=True)
    title_fr=models.CharField(max_length=100, null=True, blank=True)
    title_ru=models.CharField(max_length=100, null=True, blank=True)
    order=models.DecimalField(max_digits=5,decimal_places=3,default=0.000)
    class Meta:
        ordering = ['order']
    
    def save(self, *args, **kwargs):
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')[:100]
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')[:100]
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')[:100]
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')[:100]
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')[:100]
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class ProductFeature(models.Model):
    product = models.ForeignKey(Product, related_name='features', on_delete=models.CASCADE)
    feature=models.ForeignKey(Feature,related_name='product_features',on_delete=models.SET_NULL,blank=True,null=True)
    value=models.CharField(max_length=255,blank=True,null=True) 
    icon=models.ImageField(upload_to='products/features/',blank=True,null=True,help_text="Icon for the feature. Recommended size: 400x400px (1:1 aspect ratio).")
    show_on_card = models.BooleanField(default=False, verbose_name="Show in card")

    def __str__(self):
        return f'Features for {self.product.name}'

class ProductBulletFeature(models.Model):
    product = models.ForeignKey(Product, related_name='bullet_features', on_delete=models.CASCADE)
    title = models.CharField(max_length=255, blank=True, null=True, help_text="Bold part of the feature (e.g. 360° Screen Rotation)")
    title_ar = models.CharField(max_length=255, blank=True, null=True, help_text="Arabic bold part of the feature")
    title_hi = models.CharField(max_length=255, blank=True, null=True, help_text="Hindi bold part of the feature")
    title_es = models.CharField(max_length=255, blank=True, null=True, help_text="Spanish bold part of the feature")
    title_pt = models.CharField(max_length=255, blank=True, null=True, help_text="Portuguese bold part of the feature")
    title_fr = models.CharField(max_length=255, blank=True, null=True, help_text="French bold part of the feature")
    title_ru = models.CharField(max_length=255, blank=True, null=True, help_text="Russian bold part of the feature")
    text = models.TextField(help_text="Main description of the feature")
    text_ar = models.TextField(blank=True, null=True, help_text="Arabic main description of the feature")
    text_hi = models.TextField(blank=True, null=True, help_text="Hindi main description of the feature")
    text_es = models.TextField(blank=True, null=True, help_text="Spanish main description of the feature")
    text_pt = models.TextField(blank=True, null=True, help_text="Portuguese main description of the feature")
    text_fr = models.TextField(blank=True, null=True, help_text="French main description of the feature")
    text_ru = models.TextField(blank=True, null=True, help_text="Russian main description of the feature")
    order = models.DecimalField(max_digits=5, decimal_places=3, default=0.000)

    class Meta:
        ordering = ['order']

    def save(self, *args, **kwargs):
        # Auto-translate to Hindi if not filled or if identical to English
        if (not self.title_hi or (self.title and self.title_hi.strip().lower() == self.title.strip().lower())) and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')
        if (not self.text_hi or (self.text and self.text_hi.strip().lower() == self.text.strip().lower())) and self.text:
            self.text_hi = translate_text(self.text, target_lang='hi')

        # Auto-translate to Arabic if not filled or if identical to English
        if (not self.title_ar or (self.title and self.title_ar.strip().lower() == self.title.strip().lower())) and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')
        if (not self.text_ar or (self.text and self.text_ar.strip().lower() == self.text.strip().lower())) and self.text:
            self.text_ar = translate_text(self.text, target_lang='ar')

        # Auto-translate to Spanish if not filled or if identical to English
        if (not self.title_es or (self.title and self.title_es.strip().lower() == self.title.strip().lower())) and self.title:
            self.title_es = translate_text(self.title, target_lang='es')
        if (not self.text_es or (self.text and self.text_es.strip().lower() == self.text.strip().lower())) and self.text:
            self.text_es = translate_text(self.text, target_lang='es')

        # Auto-translate to Portuguese if not filled or if identical to English
        if (not self.title_pt or (self.title and self.title_pt.strip().lower() == self.title.strip().lower())) and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')
        if (not self.text_pt or (self.text and self.text_pt.strip().lower() == self.text.strip().lower())) and self.text:
            self.text_pt = translate_text(self.text, target_lang='pt')

        # Auto-translate to French if not filled or if identical to English
        if (not self.title_fr or (self.title and self.title_fr.strip().lower() == self.title.strip().lower())) and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')
        if (not self.text_fr or (self.text and self.text_fr.strip().lower() == self.text.strip().lower())) and self.text:
            self.text_fr = translate_text(self.text, target_lang='fr')

        # Auto-translate to Russian if not filled or if identical to English
        if (not self.title_ru or (self.title and self.title_ru.strip().lower() == self.title.strip().lower())) and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')
        if (not self.text_ru or (self.text and self.text_ru.strip().lower() == self.text.strip().lower())) and self.text:
            self.text_ru = translate_text(self.text, target_lang='ru')

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bullet feature for {self.product.name}"

class ProductSpecification(models.Model):
    product = models.ForeignKey(Product, related_name='specifications', on_delete=models.CASCADE)
    key = models.CharField(max_length=200)
    key_ar = models.CharField(max_length=200, blank=True, null=True, help_text="Arabic key")
    key_hi = models.CharField(max_length=200, blank=True, null=True, help_text="Hindi key")
    key_es = models.CharField(max_length=200, blank=True, null=True, help_text="Spanish key")
    key_pt = models.CharField(max_length=200, blank=True, null=True, help_text="Portuguese key")
    key_fr = models.CharField(max_length=200, blank=True, null=True, help_text="French key")
    key_ru = models.CharField(max_length=200, blank=True, null=True, help_text="Russian key")
    value = models.CharField(max_length=500)
    value_ar = models.CharField(max_length=500, blank=True, null=True, help_text="Arabic value")
    value_hi = models.CharField(max_length=500, blank=True, null=True, help_text="Hindi value")
    value_es = models.CharField(max_length=500, blank=True, null=True, help_text="Spanish value")
    value_pt = models.CharField(max_length=500, blank=True, null=True, help_text="Portuguese value")
    value_fr = models.CharField(max_length=500, blank=True, null=True, help_text="French value")
    value_ru = models.CharField(max_length=500, blank=True, null=True, help_text="Russian value")

    def save(self, *args, **kwargs):
        # Auto-translate to Hindi if not filled
        if not self.key_hi and self.key:
            self.key_hi = translate_text(self.key, target_lang='hi')
        if not self.value_hi and self.value:
            self.value_hi = translate_text(self.value, target_lang='hi')

        # Auto-translate to Arabic if not filled
        if not self.key_ar and self.key:
            self.key_ar = translate_text(self.key, target_lang='ar')
        if not self.value_ar and self.value:
            self.value_ar = translate_text(self.value, target_lang='ar')

        # Auto-translate to Spanish if not filled
        if not self.key_es and self.key:
            self.key_es = translate_text(self.key, target_lang='es')
        if not self.value_es and self.value:
            self.value_es = translate_text(self.value, target_lang='es')

        # Auto-translate to Portuguese if not filled
        if not self.key_pt and self.key:
            self.key_pt = translate_text(self.key, target_lang='pt')
        if not self.value_pt and self.value:
            self.value_pt = translate_text(self.value, target_lang='pt')

        # Auto-translate to French if not filled
        if not self.key_fr and self.key:
            self.key_fr = translate_text(self.key, target_lang='fr')
        if not self.value_fr and self.value:
            self.value_fr = translate_text(self.value, target_lang='fr')

        # Auto-translate to Russian if not filled
        if not self.key_ru and self.key:
            self.key_ru = translate_text(self.key, target_lang='ru')
        if not self.value_ru and self.value:
            self.value_ru = translate_text(self.value, target_lang='ru')

        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.key}: {self.value}'

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='products/gallery/',max_length=500, help_text="Recommended size: 1600x1600px (1:1 aspect ratio).")
    alt_text = models.CharField(max_length=255, blank=True, null=True, help_text="Alt text for SEO")
    order=models.DecimalField(max_digits=5,decimal_places=3,default=0.000)
    
    def __str__(self):
        return f'Image for {self.product.name}'
    
    class Meta:
        ordering = ['order']

class ProductSeo(models.Model):
    product = models.OneToOneField(Product, related_name='seo', on_delete=models.CASCADE)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    meta_image = models.ImageField(upload_to='products/seo/', blank=True, null=True, help_text="Recommended size: 2400x1260px (Social media sharing).")
    meta_keywords = models.TextField(blank=True, help_text="Comma separated keywords")
    canonical_url = models.URLField(blank=True, null=True, help_text="Canonical URL for this product page")

    def __str__(self):
        return f'SEO for {self.product.name}'

class HomepageBanner(models.Model):
    link = models.CharField(max_length=200, default='/')
    image = models.ImageField(upload_to='banners/', help_text="Recommended size: 2000x2000px (1:1 aspect ratio) for square desktop rendering. Ensure focal point is centered.")
    image_ar = models.ImageField(upload_to='banners/', blank=True, null=True, help_text="Arabic banner image. If null or empty, the default Image field is used.")
    image_ru = models.ImageField(upload_to='banners/', blank=True, null=True, help_text="Russian banner image. If null or empty, the default Image field is used.")
    image_alt = models.CharField(max_length=255, blank=True, null=True, help_text="Alt text for SEO")
    active = models.BooleanField(default=True)
    order = models.DecimalField(max_digits=5, decimal_places=3, default=0.000)
    class Meta:
        ordering = ['order']


class Offer(models.Model):
    title = models.CharField(max_length=100)
    title_ar = models.CharField(max_length=100, blank=True, null=True)
    title_hi = models.CharField(max_length=100, blank=True, null=True)
    title_es = models.CharField(max_length=100, blank=True, null=True)
    title_pt = models.CharField(max_length=100, blank=True, null=True)
    title_fr = models.CharField(max_length=100, blank=True, null=True)
    title_ru = models.CharField(max_length=100, blank=True, null=True)
    subtitle = models.CharField(max_length=100, blank=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    subtitle_ar = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    subtitle_hi = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    subtitle_es = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    subtitle_pt = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    subtitle_fr = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    subtitle_ru = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. New Arrival, Trending, Hot Pick')
    image = models.ImageField(upload_to='offers/', help_text="Size depends on position. Big: 1200x1200px, Small: 800x600px, Wide: 1600x600px.")
    button_text = models.CharField(max_length=50, default='Explore')
    button_text_ar = models.CharField(max_length=50, blank=True, null=True)
    button_text_hi = models.CharField(max_length=50, blank=True, null=True)
    button_text_es = models.CharField(max_length=50, blank=True, null=True)
    button_text_pt = models.CharField(max_length=50, blank=True, null=True)
    button_text_fr = models.CharField(max_length=50, blank=True, null=True)
    button_text_ru = models.CharField(max_length=50, blank=True, null=True)
    button_link = models.CharField(max_length=200, default='/')
    button_link_ar = models.CharField(max_length=200, blank=True, null=True)
    button_link_ru = models.CharField(max_length=200, blank=True, null=True)
    active = models.BooleanField(default=True)
    order = models.IntegerField(default=0, db_index=True)

    class Meta:
        ordering = ['order']

    def save(self, *args, **kwargs):
        # Auto-translate to Hindi if not filled
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')[:100]
        if not self.subtitle_hi and self.subtitle:
            self.subtitle_hi = translate_text(self.subtitle, target_lang='hi')[:100]
        if not self.button_text_hi and self.button_text:
            self.button_text_hi = translate_text(self.button_text, target_lang='hi')[:50]

        # Auto-translate to Arabic if not filled
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')[:100]
        if not self.subtitle_ar and self.subtitle:
            self.subtitle_ar = translate_text(self.subtitle, target_lang='ar')[:100]
        if not self.button_text_ar and self.button_text:
            self.button_text_ar = translate_text(self.button_text, target_lang='ar')[:50]

        # Auto-translate to Spanish if not filled
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')[:100]
        if not self.subtitle_es and self.subtitle:
            self.subtitle_es = translate_text(self.subtitle, target_lang='es')[:100]
        if not self.button_text_es and self.button_text:
            self.button_text_es = translate_text(self.button_text, target_lang='es')[:50]

        # Auto-translate to Portuguese if not filled
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')[:100]
        if not self.subtitle_pt and self.subtitle:
            self.subtitle_pt = translate_text(self.subtitle, target_lang='pt')[:100]
        if not self.button_text_pt and self.button_text:
            self.button_text_pt = translate_text(self.button_text, target_lang='pt')[:50]

        # Auto-translate to French if not filled
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')[:100]
        if not self.subtitle_fr and self.subtitle:
            self.subtitle_fr = translate_text(self.subtitle, target_lang='fr')[:100]
        if not self.button_text_fr and self.button_text:
            self.button_text_fr = translate_text(self.button_text, target_lang='fr')[:50]

        # Auto-translate to Russian if not filled
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')[:100]
        if not self.subtitle_ru and self.subtitle:
            self.subtitle_ru = translate_text(self.subtitle, target_lang='ru')[:100]
        if not self.button_text_ru and self.button_text:
            self.button_text_ru = translate_text(self.button_text, target_lang='ru')[:50]

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class ProductEnquiry(models.Model):
    reference_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    product = models.ForeignKey(Product, related_name='enquiries', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.reference_number:
            latest = ProductEnquiry.objects.all().order_by('-id').first()
            if latest and latest.reference_number:
                try:
                    parts = latest.reference_number.split('-')
                    if len(parts) == 2 and parts[1].isdigit():
                        next_num = int(parts[1]) + 1
                        self.reference_number = f"STE-{next_num}"
                    else:
                        self.reference_number = f"STE-{latest.id + 10001}"
                except Exception:
                    self.reference_number = f"STE-10001"
            else:
                self.reference_number = "STE-10001"
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Enquiry from {self.name} for {self.product.name}'

class ContactEnquiry(models.Model):
    name = models.CharField(max_length=100)
    company = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    subject = models.CharField(max_length=200, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    comments = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Contact Enquiries'

    def __str__(self):
        return f'Contact from {self.name} - {self.company}'

class QuoteRequest(models.Model):
    reference_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    full_name = models.CharField(max_length=100)
    company = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    requirements = models.TextField(blank=True, null=True)
    attachment = models.FileField(upload_to='quote_attachments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Quote Requests'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.reference_number:
            latest = QuoteRequest.objects.all().order_by('-id').first()
            if latest and latest.reference_number:
                try:
                    parts = latest.reference_number.split('-')
                    if len(parts) == 2 and parts[1].isdigit():
                        next_num = int(parts[1]) + 1
                        self.reference_number = f"STQ-{next_num}"
                    else:
                        self.reference_number = f"STQ-{latest.id + 10001}"
                except Exception:
                    self.reference_number = f"STQ-10001"
            else:
                self.reference_number = "STQ-10001"
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Quote Request from {self.full_name} ({self.reference_number})'

class ServiceBooking(models.Model):
    reference_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    location = models.CharField(max_length=255, blank=True, null=True)
    installation_type = models.CharField(max_length=100)
    tv_size = models.CharField(max_length=50)
    bracket = models.BooleanField(default=False)
    date = models.DateField()
    time = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.reference_number:
            latest = ServiceBooking.objects.all().order_by('-id').first()
            if latest and latest.reference_number:
                try:
                    parts = latest.reference_number.split('-')
                    if len(parts) == 2 and parts[1].isdigit():
                        next_num = int(parts[1]) + 1
                        self.reference_number = f"STB-{next_num}"
                    else:
                        self.reference_number = f"STB-{latest.id + 10003}"
                except Exception:
                    self.reference_number = f"STB-10003"
            else:
                self.reference_number = "STB-10003"
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Service Booking from {self.name} on {self.date}'

class Client(models.Model):

    name = models.CharField(max_length=100)

    image = models.ImageField(upload_to='clients/', help_text="Recommended size: 400x200px (Landscape). Transparent PNG preferred.")

    order = models.IntegerField(default=0, db_index=True)

    active = models.BooleanField(default=True)



    class Meta:

        ordering = ['order']



    def __str__(self):

        return self.name



class Catalogue(models.Model):

    title = models.CharField(max_length=100)
    title_ar = models.CharField(max_length=100, null=True, blank=True)
    title_hi = models.CharField(max_length=100, null=True, blank=True)
    title_es = models.CharField(max_length=100, null=True, blank=True)
    title_pt = models.CharField(max_length=100, null=True, blank=True)
    title_fr = models.CharField(max_length=100, null=True, blank=True)
    title_ru = models.CharField(max_length=100, null=True, blank=True)

    thumbnail = models.ImageField(upload_to='catalogues/thumbnails/', help_text="Recommended size: 600x800px (Portrait/Cover).")

    file = models.FileField(upload_to='catalogues/files/')

    order = models.IntegerField(default=0, db_index=True)

    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def save(self, *args, **kwargs):
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')[:100]
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')[:100]
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')[:100]
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')[:100]
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')[:100]
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class Certificate(models.Model):
    title = models.CharField(max_length=100)
    title_ar = models.CharField(max_length=100, null=True, blank=True)
    title_hi = models.CharField(max_length=100, null=True, blank=True)
    title_es = models.CharField(max_length=100, null=True, blank=True)
    title_pt = models.CharField(max_length=100, null=True, blank=True)
    title_fr = models.CharField(max_length=100, null=True, blank=True)
    title_ru = models.CharField(max_length=100, null=True, blank=True)

    thumbnail = models.ImageField(upload_to='certificates/thumbnails/', help_text="Recommended size: 800x600px (Landscape).")

    file = models.FileField(upload_to='certificates/files/')

    order = models.IntegerField(default=0, db_index=True)

    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def save(self, *args, **kwargs):
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')[:100]
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')[:100]
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')[:100]
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')[:100]
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')[:100]
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title







class Gallery(models.Model):
    category = models.ForeignKey(Category, related_name='gallery_images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='gallery/', help_text="Recommended size: 1600x1200px (Landscape).")
    title = models.CharField(max_length=100, blank=True)
    title_ar = models.CharField(max_length=100, blank=True, null=True)
    title_ru = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Gallery'

    def __str__(self):
        return f'Gallery image for {self.category.name}'

class PageBanner(models.Model):
    PAGE_CHOICES = [
        ('gallery', 'Gallery'),
        ('career', 'Career'),
        ('blog', 'Blog'),
    ]
    page = models.CharField(max_length=50, choices=PAGE_CHOICES, unique=True)
    title = models.CharField(max_length=100)
    subtitle = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    button_text = models.CharField(max_length=50, blank=True, default='Explore')
    button_link = models.CharField(max_length=200, blank=True, default='/')
    image = models.ImageField(upload_to='page_banners/', help_text="Recommended size: 3200x1200px (Wide landscape).")
    
    def __str__(self):
        return f'Banner for {self.get_page_display()}'

class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200, blank=True, null=True)
    title_hi = models.CharField(max_length=200, blank=True, null=True)
    title_es = models.CharField(max_length=200, blank=True, null=True)
    title_pt = models.CharField(max_length=200, blank=True, null=True)
    title_fr = models.CharField(max_length=200, blank=True, null=True)
    title_ru = models.CharField(max_length=200, blank=True, null=True)
    slug = models.SlugField(unique=True, blank=True)
    image = models.ImageField(upload_to='blog/', help_text="Recommended size: 1600x1000px (Landscape).")
    image_ar = models.ImageField(upload_to='blog/', blank=True, null=True, help_text="Recommended size: 1600x1000px (Landscape).")
    image_ru = models.ImageField(upload_to='blog/', blank=True, null=True, help_text="Recommended size: 1600x1000px (Landscape).")
    content = models.TextField()
    content_ar = models.TextField(blank=True, null=True)
    content_hi = models.TextField(blank=True, null=True)
    content_es = models.TextField(blank=True, null=True)
    content_pt = models.TextField(blank=True, null=True)
    content_fr = models.TextField(blank=True, null=True)
    content_ru = models.TextField(blank=True, null=True)
    short_description = models.TextField(blank=True, help_text="Summary displayed on the list page")
    short_description_ar = models.TextField(blank=True, null=True, help_text="Summary displayed on the list page")
    short_description_hi = models.TextField(blank=True, null=True, help_text="Summary displayed on the list page")
    short_description_es = models.TextField(blank=True, null=True, help_text="Summary displayed on the list page")
    short_description_pt = models.TextField(blank=True, null=True, help_text="Summary displayed on the list page")
    short_description_fr = models.TextField(blank=True, null=True, help_text="Summary displayed on the list page")
    short_description_ru = models.TextField(blank=True, null=True, help_text="Summary displayed on the list page")
    tags = models.TextField(blank=True, help_text="Comma separated tags, e.g. Tech, News, Update")
    author = models.CharField(max_length=100, default="Admin")
    author_ar = models.CharField(max_length=100, blank=True, null=True)
    author_hi = models.CharField(max_length=100, blank=True, null=True)
    author_es = models.CharField(max_length=100, blank=True, null=True)
    author_pt = models.CharField(max_length=100, blank=True, null=True)
    author_fr = models.CharField(max_length=100, blank=True, null=True)
    author_ru = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        # Auto-translate to Hindi if not filled
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')
        if not self.short_description_hi and self.short_description:
            self.short_description_hi = translate_text(self.short_description, target_lang='hi')
        if not self.content_hi and self.content:
            self.content_hi = translate_text(self.content, target_lang='hi')
        if not self.author_hi and self.author:
            self.author_hi = translate_text(self.author, target_lang='hi')

        # Auto-translate to Arabic if not filled
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')
        if not self.short_description_ar and self.short_description:
            self.short_description_ar = translate_text(self.short_description, target_lang='ar')
        if not self.content_ar and self.content:
            self.content_ar = translate_text(self.content, target_lang='ar')

        # Auto-translate to Spanish if not filled
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')
        if not self.short_description_es and self.short_description:
            self.short_description_es = translate_text(self.short_description, target_lang='es')
        if not self.content_es and self.content:
            self.content_es = translate_text(self.content, target_lang='es')
        if not self.author_es and self.author:
            self.author_es = translate_text(self.author, target_lang='es')

        # Auto-translate to Portuguese if not filled
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')
        if not self.short_description_pt and self.short_description:
            self.short_description_pt = translate_text(self.short_description, target_lang='pt')
        if not self.content_pt and self.content:
            self.content_pt = translate_text(self.content, target_lang='pt')
        if not self.author_pt and self.author:
            self.author_pt = translate_text(self.author, target_lang='pt')

        # Auto-translate to French if not filled
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')
        if not self.short_description_fr and self.short_description:
            self.short_description_fr = translate_text(self.short_description, target_lang='fr')
        if not self.content_fr and self.content:
            self.content_fr = translate_text(self.content, target_lang='fr')
        if not self.author_fr and self.author:
            self.author_fr = translate_text(self.author, target_lang='fr')

        # Auto-translate to Russian if not filled
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')
        if not self.short_description_ru and self.short_description:
            self.short_description_ru = translate_text(self.short_description, target_lang='ru')
        if not self.content_ru and self.content:
            self.content_ru = translate_text(self.content, target_lang='ru')
        if not self.author_ru and self.author:
            self.author_ru = translate_text(self.author, target_lang='ru')

        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

class Project(models.Model):

    title = models.CharField(max_length=100)
    title_ar = models.CharField(max_length=100, blank=True, null=True)
    title_hi = models.CharField(max_length=100, blank=True, null=True)
    title_es = models.CharField(max_length=100, blank=True, null=True)
    title_pt = models.CharField(max_length=100, blank=True, null=True)
    title_fr = models.CharField(max_length=100, blank=True, null=True)
    title_ru = models.CharField(max_length=100, blank=True, null=True)

    subtitle = models.CharField(max_length=100, blank=True)
    subtitle_ar = models.CharField(max_length=100, blank=True, null=True)
    subtitle_hi = models.CharField(max_length=100, blank=True, null=True)
    subtitle_es = models.CharField(max_length=100, blank=True, null=True)
    subtitle_pt = models.CharField(max_length=100, blank=True, null=True)
    subtitle_fr = models.CharField(max_length=100, blank=True, null=True)
    subtitle_ru = models.CharField(max_length=100, blank=True, null=True)

    location = models.CharField(max_length=100, blank=True)
    location_ar = models.CharField(max_length=100, blank=True, null=True)
    location_hi = models.CharField(max_length=100, blank=True, null=True)
    location_es = models.CharField(max_length=100, blank=True, null=True)
    location_pt = models.CharField(max_length=100, blank=True, null=True)
    location_fr = models.CharField(max_length=100, blank=True, null=True)
    location_ru = models.CharField(max_length=100, blank=True, null=True)

    image = models.ImageField(upload_to='projects/', help_text="Recommended size: 1200x800px (Landscape).")

    order = models.IntegerField(default=0, db_index=True)

    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def save(self, *args, **kwargs):
        # Auto-translate to Hindi if not filled
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')[:100]
        if not self.subtitle_hi and self.subtitle:
            self.subtitle_hi = translate_text(self.subtitle, target_lang='hi')[:100]
        if not self.location_hi and self.location:
            self.location_hi = translate_text(self.location, target_lang='hi')[:100]

        # Auto-translate to Arabic if not filled
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')[:100]
        if not self.subtitle_ar and self.subtitle:
            self.subtitle_ar = translate_text(self.subtitle, target_lang='ar')[:100]
        if not self.location_ar and self.location:
            self.location_ar = translate_text(self.location, target_lang='ar')[:100]

        # Auto-translate to Spanish if not filled
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')[:100]
        if not self.subtitle_es and self.subtitle:
            self.subtitle_es = translate_text(self.subtitle, target_lang='es')[:100]
        if not self.location_es and self.location:
            self.location_es = translate_text(self.location, target_lang='es')[:100]

        # Auto-translate to Portuguese if not filled
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')[:100]
        if not self.subtitle_pt and self.subtitle:
            self.subtitle_pt = translate_text(self.subtitle, target_lang='pt')[:100]
        if not self.location_pt and self.location:
            self.location_pt = translate_text(self.location, target_lang='pt')[:100]

        # Auto-translate to French if not filled
        if not self.title_fr and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')[:100]
        if not self.subtitle_fr and self.subtitle:
            self.subtitle_fr = translate_text(self.subtitle, target_lang='fr')[:100]
        if not self.location_fr and self.location:
            self.location_fr = translate_text(self.location, target_lang='fr')[:100]

        # Auto-translate to Russian if not filled
        if not self.title_ru and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')[:100]
        if not self.subtitle_ru and self.subtitle:
            self.subtitle_ru = translate_text(self.subtitle, target_lang='ru')[:100]
        if not self.location_ru and self.location:
            self.location_ru = translate_text(self.location, target_lang='ru')[:100]

        super().save(*args, **kwargs)



    def __str__(self):

        return self.title



class SEOPage(models.Model):

    PAGE_CHOICES = [

        ('home', 'Home'),

        ('about', 'About Us'),

        ('services', 'Services'),

        ('support', 'Support'),

        ('gallery', 'Gallery'),

        ('career', 'Career'),

        ('blog', 'Blog'),

        ('contact', 'Contact'),

        ('news', 'News & Media'),

    ]

    page = models.CharField(max_length=50, choices=PAGE_CHOICES, unique=True)

    meta_title = models.CharField(max_length=200, blank=True)

    meta_description = models.TextField(blank=True)

    meta_image = models.ImageField(upload_to='seo/', blank=True, null=True, help_text="Recommended size: 2400x1260px (Social media sharing).")

    meta_keywords = models.TextField(blank=True, help_text="Comma separated keywords")

    canonical_url = models.URLField(blank=True, null=True, help_text="Canonical URL for this page")


    def __str__(self):

        return self.get_page_display()


class SiteSettings(models.Model):
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    phone_number2 = models.CharField(max_length=20, blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    youtube = models.URLField(blank=True, null=True)
    x = models.URLField(blank=True, null=True, verbose_name="X (Twitter)")
    whatsapp_channel=models.CharField(max_length=100,blank=True,null=True)
    whatsapp = models.CharField(max_length=20, blank=True, null=True)
    service_whatsapp = models.CharField(max_length=20, blank=True, null=True, help_text="WhatsApp number for service page")
    
    address_heading = models.CharField(max_length=100, blank=True, null=True, default="Our Office")
    address_heading_ar = models.CharField(max_length=100, blank=True, null=True, default="Our Office")
    address_heading_ru = models.CharField(max_length=100, blank=True, null=True, default="Our Office")
    address = models.TextField(blank=True, null=True, help_text="Enter address with line breaks")
    address_ar = models.TextField(blank=True, null=True, help_text="Enter address with line breaks")
    address_ru = models.TextField(blank=True, null=True, help_text="Enter address with line breaks")
    google_map_link = models.URLField(blank=True, null=True, help_text="Google Maps Location URL")

    demo = models.BooleanField(default=False, help_text="If checked, adds 'noindex' to meta tags")

    email_host = models.CharField(max_length=255)
    email_host_user = models.CharField(max_length=255)
    email_host_password = models.CharField(max_length=255)
    admin_email = models.TextField(blank=True, null=True, help_text="Email address(es) to receive contact form submissions. Separate multiple emails with a comma (e.g. admin@example.com, support@example.com)")
    
    enable_captcha = models.BooleanField(default=True, help_text="Enable/Disable captcha verification for all forms")

    class Meta:
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return "Site Settings"


class Service(models.Model):
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True, null=True)
    name_hi = models.CharField(max_length=100, blank=True, null=True)
    name_es = models.CharField(max_length=100, blank=True, null=True)
    name_pt = models.CharField(max_length=100, blank=True, null=True)
    name_fr = models.CharField(max_length=100, blank=True, null=True)
    name_ru = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True)
    description_ar = models.TextField(blank=True, null=True)
    description_hi = models.TextField(blank=True, null=True)
    description_es = models.TextField(blank=True, null=True)
    description_pt = models.TextField(blank=True, null=True)
    description_fr = models.TextField(blank=True, null=True)
    description_ru = models.TextField(blank=True, null=True)
    active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.name_hi and self.name:
            self.name_hi = translate_text(self.name, target_lang='hi')[:100]
        if not self.name_ar and self.name:
            self.name_ar = translate_text(self.name, target_lang='ar')[:100]
        if not self.name_es and self.name:
            self.name_es = translate_text(self.name, target_lang='es')[:100]
        if not self.name_pt and self.name:
            self.name_pt = translate_text(self.name, target_lang='pt')[:100]
        if not self.name_fr and self.name:
            self.name_fr = translate_text(self.name, target_lang='fr')[:100]
        if not self.name_ru and self.name:
            self.name_ru = translate_text(self.name, target_lang='ru')[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class InstallationType(models.Model):
    service = models.ForeignKey(Service, related_name='installation_types', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True, null=True)
    name_hi = models.CharField(max_length=100, blank=True, null=True)
    name_es = models.CharField(max_length=100, blank=True, null=True)
    name_pt = models.CharField(max_length=100, blank=True, null=True)
    name_fr = models.CharField(max_length=100, blank=True, null=True)
    name_ru = models.CharField(max_length=100, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.name_hi and self.name:
            self.name_hi = translate_text(self.name, target_lang='hi')[:100]
        if not self.name_ar and self.name:
            self.name_ar = translate_text(self.name, target_lang='ar')[:100]
        if not self.name_es and self.name:
            self.name_es = translate_text(self.name, target_lang='es')[:100]
        if not self.name_pt and self.name:
            self.name_pt = translate_text(self.name, target_lang='pt')[:100]
        if not self.name_fr and self.name:
            self.name_fr = translate_text(self.name, target_lang='fr')[:100]
        if not self.name_ru and self.name:
            self.name_ru = translate_text(self.name, target_lang='ru')[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class TVSize(models.Model):
    service = models.ForeignKey(Service, related_name='tv_sizes', on_delete=models.CASCADE)
    size = models.CharField(max_length=50)
    size_ar = models.CharField(max_length=50, blank=True, null=True)
    size_hi = models.CharField(max_length=50, blank=True, null=True)
    size_es = models.CharField(max_length=50, blank=True, null=True)
    size_pt = models.CharField(max_length=50, blank=True, null=True)
    size_fr = models.CharField(max_length=50, blank=True, null=True)
    size_ru = models.CharField(max_length=50, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.size_hi and self.size:
            self.size_hi = translate_text(self.size, target_lang='hi')
        if not self.size_ar and self.size:
            self.size_ar = translate_text(self.size, target_lang='ar')
        if not self.size_es and self.size:
            self.size_es = translate_text(self.size, target_lang='es')
        if not self.size_pt and self.size:
            self.size_pt = translate_text(self.size, target_lang='pt')
        if not self.size_fr and self.size:
            self.size_fr = translate_text(self.size, target_lang='fr')
        if not self.size_ru and self.size:
            self.size_ru = translate_text(self.size, target_lang='ru')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.size

class AvailableTime(models.Model):
    service = models.ForeignKey(Service, related_name='available_times', on_delete=models.CASCADE)
    time_slot = models.CharField(max_length=100)
    time_slot_ar = models.CharField(max_length=100, blank=True, null=True)
    time_slot_hi = models.CharField(max_length=100, blank=True, null=True)
    time_slot_es = models.CharField(max_length=100, blank=True, null=True)
    time_slot_pt = models.CharField(max_length=100, blank=True, null=True)
    time_slot_fr = models.CharField(max_length=100, blank=True, null=True)
    time_slot_ru = models.CharField(max_length=100, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.time_slot_hi and self.time_slot:
            self.time_slot_hi = translate_text(self.time_slot, target_lang='hi')
        if not self.time_slot_ar and self.time_slot:
            self.time_slot_ar = translate_text(self.time_slot, target_lang='ar')
        if not self.time_slot_es and self.time_slot:
            self.time_slot_es = translate_text(self.time_slot, target_lang='es')
        if not self.time_slot_pt and self.time_slot:
            self.time_slot_pt = translate_text(self.time_slot, target_lang='pt')
        if not self.time_slot_fr and self.time_slot:
            self.time_slot_fr = translate_text(self.time_slot, target_lang='fr')
        if not self.time_slot_ru and self.time_slot:
            self.time_slot_ru = translate_text(self.time_slot, target_lang='ru')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.time_slot

class ServiceFAQ(models.Model):
    question = models.CharField(max_length=255)
    question_ar = models.CharField(max_length=255, blank=True, null=True)
    question_hi = models.CharField(max_length=255, blank=True, null=True)
    question_es = models.CharField(max_length=255, blank=True, null=True)
    question_pt = models.CharField(max_length=255, blank=True, null=True)
    question_fr = models.CharField(max_length=255, blank=True, null=True)
    question_ru = models.CharField(max_length=255, blank=True, null=True)
    answer = models.TextField()
    answer_ar = models.TextField(blank=True, null=True)
    answer_hi = models.TextField(blank=True, null=True)
    answer_es = models.TextField(blank=True, null=True)
    answer_pt = models.TextField(blank=True, null=True)
    answer_fr = models.TextField(blank=True, null=True)
    answer_ru = models.TextField(blank=True, null=True)
    order = models.IntegerField(default=0, db_index=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Service FAQ'
        verbose_name_plural = 'Service FAQs'

    def save(self, *args, **kwargs):
        # Auto-translate to Hindi if not filled
        if not self.question_hi and self.question:
            self.question_hi = translate_text(self.question, target_lang='hi')
        if not self.answer_hi and self.answer:
            self.answer_hi = translate_text(self.answer, target_lang='hi')

        # Auto-translate to Arabic if not filled
        if not self.question_ar and self.question:
            self.question_ar = translate_text(self.question, target_lang='ar')
        if not self.answer_ar and self.answer:
            self.answer_ar = translate_text(self.answer, target_lang='ar')

        # Auto-translate to Spanish if not filled
        if not self.question_es and self.question:
            self.question_es = translate_text(self.question, target_lang='es')
        if not self.answer_es and self.answer:
            self.answer_es = translate_text(self.answer, target_lang='es')

        # Auto-translate to Portuguese if not filled
        if not self.question_pt and self.question:
            self.question_pt = translate_text(self.question, target_lang='pt')
        if not self.answer_pt and self.answer:
            self.answer_pt = translate_text(self.answer, target_lang='pt')

        # Auto-translate to French if not filled or if same as English
        if (not self.question_fr or self.question_fr == self.question) and self.question:
            self.question_fr = translate_text(self.question, target_lang='fr')
        if (not self.answer_fr or self.answer_fr == self.answer) and self.answer:
            self.answer_fr = translate_text(self.answer, target_lang='fr')

        # Auto-translate to Russian if not filled or if same as English
        if (not self.question_ru or self.question_ru == self.question) and self.question:
            self.question_ru = translate_text(self.question, target_lang='ru')
        if (not self.answer_ru or self.answer_ru == self.answer) and self.answer:
            self.answer_ru = translate_text(self.answer, target_lang='ru')

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.question}"



class CareerPosition(models.Model):
    name = models.CharField(max_length=100)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class CareerApplication(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    position = models.CharField(max_length=100,blank=True,null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20)
    cv = models.FileField(upload_to='career_cvs/')
    cover_letter = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.position}"



class GlobalLocation(models.Model):
    country = models.CharField(max_length=100)
    country_ar = models.CharField(max_length=100, blank=True, null=True)
    country_ru = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField()
    address_ar = models.TextField(blank=True, null=True)
    address_ru = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True, help_text='Office phone number (e.g. +91 96050 37980)')
    email = models.EmailField()
    image = models.ImageField(upload_to='global_locations/', blank=True, null=True, help_text='Office / Showroom photo shown in Global Offices card')
    map_iframe = models.TextField(help_text='Paste the full iframe code from Google Maps (Share -> Embed a map)')
    map_link = models.URLField(help_text='Google Maps Link (for Get Directions button)')
    active = models.BooleanField(default=True)
    order = models.IntegerField(default=0, db_index=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.country

class HomeStatistic(models.Model):
    value = models.IntegerField(help_text="Numeric value for the counter (e.g. 100 for 100K)")
    value_ar = models.CharField(max_length=50, blank=True, null=True, help_text="Optional Arabic value override")
    value_ru = models.CharField(max_length=50, blank=True, null=True, help_text="Optional Russian value override")
    label = models.CharField(max_length=100, help_text="Label below the number (e.g. Projects)")
    label_ar = models.CharField(max_length=100, blank=True, null=True, help_text="Arabic label below the number")
    label_ru = models.CharField(max_length=100, blank=True, null=True, help_text="Russian label below the number")
    suffix = models.CharField(max_length=20, blank=True, help_text="Suffix after number (e.g. K+, +)")
    icon = models.ImageField(upload_to='statistics/', blank=True, null=True, help_text="Optional icon")
    order = models.IntegerField(default=0, db_index=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.value}{self.suffix} - {self.label}"

class ServiceStatistic(models.Model):
    value = models.IntegerField(help_text="Numeric value for the counter (e.g. 100 for 100K)")
    value_ar = models.CharField(max_length=50, blank=True, null=True, help_text="Optional Arabic value override")
    value_ru = models.CharField(max_length=50, blank=True, null=True, help_text="Optional Russian value override")
    label = models.CharField(max_length=100, help_text="Label below the number (e.g. Projects)")
    label_ar = models.CharField(max_length=100, blank=True, null=True, help_text="Arabic label below the number")
    label_ru = models.CharField(max_length=100, blank=True, null=True, help_text="Russian label below the number")
    suffix = models.CharField(max_length=20, blank=True, help_text="Suffix after number (e.g. K+, +)")
    icon = models.ImageField(upload_to='service_statistics/', blank=True, null=True, help_text="Optional icon")
    order = models.IntegerField(default=0, db_index=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.value}{self.suffix} - {self.label}"

class LogEntryExtra(models.Model):
    log_entry = models.OneToOneField(LogEntry, on_delete=models.CASCADE, related_name="extra")
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"{self.log_entry_id} - {self.ip_address}"

    class Meta:
        verbose_name = "Log Entry"
        verbose_name_plural = "Log Entries"
    
class NewsCategory(models.Model):
    name = models.CharField(max_length=120, unique=True)  # "Corporate News"
    slug = models.SlugField(max_length=140, unique=True,blank=True)  # "corporate-news"
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def save(self,*args,**kwargs):
        if not self.slug:
            base_slug=slugify(self.name)
            slug = base_slug
            counter = 1

            while NewsCategory.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base_slug}-{counter}"

            self.slug = slug

        super().save(*args, **kwargs)


    def __str__(self):
        return self.name
    

class NewsPost(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    category = models.ForeignKey(
        NewsCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="posts"
    )

    title = models.CharField(max_length=255)
    title_ar = models.CharField(max_length=255, blank=True, null=True)
    title_hi = models.CharField(max_length=255, blank=True, null=True)
    title_es = models.CharField(max_length=255, blank=True, null=True)
    title_pt = models.CharField(max_length=255, blank=True, null=True)
    title_fr = models.CharField(max_length=255, blank=True, null=True)
    title_ru = models.CharField(max_length=255, blank=True, null=True)
    slug = models.SlugField(max_length=300, unique=True, blank=True)

    # For cards
    cover_image = models.ImageField(upload_to="news/", blank=True, null=True)

    # Main content (simple version)
    content = models.TextField()  # later you can replace with RichTextField / EditorJS\
    content_ar = models.TextField(blank=True, null=True)
    content_hi = models.TextField(blank=True, null=True)
    content_es = models.TextField(blank=True, null=True)
    content_pt = models.TextField(blank=True, null=True)
    content_fr = models.TextField(blank=True, null=True)
    content_ru = models.TextField(blank=True, null=True)
    video_url=models.URLField(blank=True,null=True)

    # Publishing
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Control latest updates ordering (optional)
    order = models.DecimalField(max_digits=5,decimal_places=3,default=10.000,db_index=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # Auto slug
        if not self.slug:
            base = slugify(self.title)
            slug = base
            i = 1
            while NewsPost.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug

        # Auto set published_at when publishing
        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()

        # Auto-translate to Hindi if not filled
        if not self.title_hi and self.title:
            self.title_hi = translate_text(self.title, target_lang='hi')
        if not self.content_hi and self.content:
            self.content_hi = translate_text(self.content, target_lang='hi')

        # Auto-translate to Arabic if not filled
        if not self.title_ar and self.title:
            self.title_ar = translate_text(self.title, target_lang='ar')
        if not self.content_ar and self.content:
            self.content_ar = translate_text(self.content, target_lang='ar')

        # Auto-translate to Spanish if not filled
        if not self.title_es and self.title:
            self.title_es = translate_text(self.title, target_lang='es')
        if not self.content_es and self.content:
            self.content_es = translate_text(self.content, target_lang='es')

        # Auto-translate to Portuguese if not filled
        if not self.title_pt and self.title:
            self.title_pt = translate_text(self.title, target_lang='pt')
        if not self.content_pt and self.content:
            self.content_pt = translate_text(self.content, target_lang='pt')

        # Auto-translate to French if not filled or if same as English
        if (not self.title_fr or self.title_fr == self.title) and self.title:
            self.title_fr = translate_text(self.title, target_lang='fr')
        if (not self.content_fr or self.content_fr == self.content) and self.content:
            self.content_fr = translate_text(self.content, target_lang='fr')

        # Auto-translate to Russian if not filled or if same as English
        if (not self.title_ru or self.title_ru == self.title) and self.title:
            self.title_ru = translate_text(self.title, target_lang='ru')
        if (not self.content_ru or self.content_ru == self.content) and self.content:
            self.content_ru = translate_text(self.content, target_lang='ru')

        super().save(*args, **kwargs)


class BranchLocation(models.Model):
    ICON_CHOICES = [
        ('store', 'Store / Showroom'),
        ('building', 'Corporate Office'),
        ('warehouse', 'Warehouse'),
        ('map-marker-alt', 'Other Location'),
    ]

    title = models.CharField(max_length=120, help_text="e.g. Showroom")
    title_ar = models.CharField(max_length=120, blank=True, null=True, help_text="Arabic title")
    title_ru = models.CharField(max_length=120, blank=True, null=True, help_text="Russian title")
    icon = models.CharField(max_length=30, choices=ICON_CHOICES, default='store')
    
    address = models.TextField(help_text="Line breaks will be preserved on the frontend")
    address_ar = models.TextField(blank=True, null=True, help_text="Arabic address")
    address_ru = models.TextField(blank=True, null=True, help_text="Russian address")
    
    tel1 = models.CharField(max_length=50, blank=True, null=True, help_text="Primary telephone / mobile")
    tel2 = models.CharField(max_length=50, blank=True, null=True, help_text="Secondary telephone / mobile")
    email = models.EmailField(blank=True, null=True)
    
    working_hours = models.TextField(blank=True, null=True, help_text="e.g. Monday to Saturday 09.00am to 10.00 pm | Sunday: Holiday")
    working_hours_ar = models.TextField(blank=True, null=True, help_text="Arabic working hours")
    working_hours_ru = models.TextField(blank=True, null=True, help_text="Russian working hours")
    
    active = models.BooleanField(default=True, db_index=True)
    order = models.IntegerField(default=0, db_index=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


# =====================================================================
# Signals for WebP conversion on product image upload
# =====================================================================
@receiver(pre_save, sender=Product)
def product_pre_save_webp(sender, instance, **kwargs):
    """
    Automatically converts new product images to WebP format.
    Safely skips existing images and handles errors gracefully.
    """
    if hasattr(instance, 'generate_slug_path'):
        instance.generate_slug_path()

    for field_name in ('main_image', 'drawing_image', 'box_3d_image'):
        field_file = getattr(instance, field_name, None)
        if field_file:
            convert_image_to_webp(field_file)


@receiver(pre_save, sender=ProductImage)
def product_image_pre_save_webp(sender, instance, **kwargs):
    """
    Automatically converts gallery images of a product to WebP format.
    """
    if instance.image:
        convert_image_to_webp(instance.image)



# =====================================================================
# Visitor Analytics Model
# =====================================================================
class VisitorLog(models.Model):
    DEVICE_CHOICES = [
        ('desktop', 'Desktop'),
        ('mobile', 'Mobile'),
        ('tablet', 'Tablet'),
        ('bot', 'Bot / Crawler'),
    ]

    ip_address = models.CharField(max_length=50, db_index=True)
    country = models.CharField(max_length=100, default='Unknown', db_index=True)
    country_code = models.CharField(max_length=10, blank=True, null=True, db_index=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    path = models.CharField(max_length=500, db_index=True)
    referrer = models.CharField(max_length=500, blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    device_type = models.CharField(max_length=20, choices=DEVICE_CHOICES, default='desktop', db_index=True)
    is_bot = models.BooleanField(default=False, db_index=True)
    session_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Visitor Log'
        verbose_name = 'Visitor Report'
        verbose_name_plural = 'Visitor Reports'
        indexes = [
            models.Index(fields=['created_at', 'is_bot']),
            models.Index(fields=['ip_address', 'created_at']),
            models.Index(fields=['country', 'created_at']),
        ]

    def __str__(self):
        return f"{self.ip_address} ({self.country}) - {self.path} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"



class CountrySetting(models.Model):
    COUNTRY_CHOICES = [
        ('ae', 'UAE (United Arab Emirates)'),
        ('sa', 'Saudi Arabia'),
        ('qa', 'Qatar'),
        ('kw', 'Kuwait'),
        ('bh', 'Bahrain'),
        ('om', 'Oman'),
    ]

    country_code = models.CharField(max_length=5, choices=COUNTRY_CHOICES, unique=True, db_index=True)
    country_name = models.CharField(max_length=100)
    country_name_ar = models.CharField(max_length=100, blank=True, null=True)
    country_name_ru = models.CharField(max_length=100, blank=True, null=True)

    # Contact Details
    company_name = models.CharField(max_length=200, blank=True, null=True, help_text="e.g. Skill Mount Trading WLL - Bahrain")
    copyright_text = models.CharField(max_length=255, blank=True, null=True, help_text="e.g. Skill Mount Trading WLL - Bahrain")
    phone = models.CharField(max_length=50, blank=True, null=True, help_text="Landline phone")
    mobile = models.CharField(max_length=50, blank=True, null=True, help_text="Mobile / Secondary phone")
    email = models.EmailField(blank=True, null=True)
    whatsapp = models.CharField(max_length=50, blank=True, null=True, help_text="WhatsApp number with country code")

    # Address
    address_heading = models.CharField(max_length=100, default="Our Office", blank=True, null=True)
    address_heading_ar = models.CharField(max_length=100, blank=True, null=True)
    address_heading_ru = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True, null=True, help_text="English Address")
    address_ar = models.TextField(blank=True, null=True, help_text="Arabic Address")
    address_ru = models.TextField(blank=True, null=True, help_text="Russian Address")
    google_map_link = models.URLField(max_length=500, blank=True, null=True, help_text="Google Maps link for this country/office")
    google_map_embed_url = models.TextField(blank=True, null=True, help_text="Google Maps Embed URL (https://www.google.com/maps/embed?pb=... or full iframe embed code)")

    active = models.BooleanField(default=True, db_index=True)
    order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        verbose_name = "Country Setting"
        verbose_name_plural = "Country Settings"
        ordering = ['order', 'country_name']

    def __str__(self):
        return f"{self.country_name} ({self.country_code.upper()})"
