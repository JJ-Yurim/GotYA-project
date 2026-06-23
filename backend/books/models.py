from django.db import models

from tastes.models import ContentItem


class BookDetail(models.Model):
    content_item = models.OneToOneField(
        ContentItem,
        on_delete=models.CASCADE,
        related_name="book_detail",
    )
    item_id = models.PositiveBigIntegerField(unique=True)
    isbn10 = models.CharField(max_length=20, null=True, blank=True)
    isbn13 = models.CharField(max_length=20, null=True, blank=True)
    author = models.CharField(max_length=500)
    publisher = models.CharField(max_length=255)
    pub_date = models.DateField()
    sales_point = models.PositiveIntegerField(null=True, blank=True)
    customer_review_rank = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        db_table = "book_details"
        ordering = ["-pub_date", "-sales_point"]

    def __str__(self):
        return self.content_item.title


class BookCategory(models.Model):
    name = models.CharField(max_length=500, unique=True)
    books = models.ManyToManyField(
        BookDetail,
        through="BookCategoryMap",
        related_name="categories",
        blank=True,
    )

    class Meta:
        db_table = "book_categories"
        ordering = ["name"]
        verbose_name_plural = "book categories"

    def __str__(self):
        return self.name


class BookCategoryMap(models.Model):
    book_detail = models.ForeignKey(
        BookDetail,
        on_delete=models.CASCADE,
        related_name="category_links",
    )
    category = models.ForeignKey(
        BookCategory,
        on_delete=models.CASCADE,
        related_name="book_links",
    )

    class Meta:
        db_table = "book_category_map"
        constraints = [
            models.UniqueConstraint(
                fields=["book_detail", "category"],
                name="unique_book_category",
            )
        ]
