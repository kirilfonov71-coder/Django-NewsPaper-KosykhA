from django.db import models
from django.contrib.auth.models import User #тут я импортирую встроенную модель User


class Author(models.Model):
    user = models.OneToOneField(User, on_delete = models.CASCADE) # делаю связь 1 к 1 с user и пишу что делать при удалении
    rating = models.IntegerField(default = 0) # это переменная для хранения рейтинга, и чтобы он по умолчанию был 0
    
    def __str__(self): #добавляю для красоты отображения, знаю что необязательно
        return f"Автор: {self.user.username}"
        
    def update_rating(self):
        posts_rating = sum(post.rating for post in self.post_set.all()) * 3 # суммарный рейтинг каждой статьи автора умножается на 3
        comments_rating = sum(comment.rating for comment in Comment.objects.filter(user = self.user)) # суммарный рейтинг всех комментариев автора
        posts_comments_rating = sum( # суммарный рейтинг всех комментариев к статьям
            comment.rating
            for post in self.post_set.all()
            for comment in post.comment_set.all()
        )

        self.rating = posts_rating + comments_rating + posts_comments_rating # общий рейтинг итоговый
        self.save()


class Category(models.Model):
    name = models.CharField(max_length = 255, unique = True) # длину названия ставлю 255, уникальность по условию задания

    def __str__(self): #добавляю для красоты отображения, знаю что необязательно
        return f"Категория: {self.name}"


class Post(models.Model):
    ARTICLE = 'ART'
    NEWS = 'NEW'
    POST_TYPES = [
        (ARTICLE, 'Статья'),
        (NEWS, 'Новость'),
    ]

    author = models.ForeignKey(Author, on_delete = models.CASCADE) # связь 1 ко многим с моделью Author
    post_type = models.CharField(max_length = 3, choices = POST_TYPES, default = ARTICLE) # выбрать статья или новость, ограничили варианты кортежем выше
    when_created = models.DateTimeField(auto_now_add = True) # ставлю дату и время при создании поста
    categories = models.ManyToManyField(Category, through = 'PostCategory') # связь многие ко многим с категориями
    title = models.CharField(max_length = 255) # заголовок длиной 255 символов
    text = models.TextField() # текст поста
    rating = models.IntegerField(default = 0) # рейтинг статьи, по умолчанию 0

    def __str__(self): #добавляю для красоты отображения, знаю что необязательно
        post_type_display = "Статья" if self.post_type == 'ART' else "Новость"
        return f"{post_type_display}: {self.title[:65]}"
            
    def like(self): # если ставится лайк то рейтинг увеличивается на 1
        self.rating += 1
        self.save()

    def dislike(self): # если ставится дизлайк то соответственно рейтинг уменьшается на 1
        self.rating -= 1
        self.save()

    def preview(self):
        if len(self.text) > 124: # если текст больше чем 124 символа
            return self.text[:124] + '...'  # берем 124 символа и добавляем многоточие
        else:
            return self.text  # иначе возвращаю весь текст

class PostCategory(models.Model):
    post = models.ForeignKey(Post, on_delete = models.CASCADE) # связь многие ко многим с Post
    category = models.ForeignKey(Category, on_delete = models.CASCADE) # связь многие ко многим с category

    def __str__(self): #добавляю для красоты отображения, знаю что необязательно
        return f"Связь: Пост '{self.post.title[:30]}' → Категория '{self.category.name}'"

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete = models.CASCADE) # где оставлен комментарий, к какому посту
    user = models.ForeignKey(User, on_delete = models.CASCADE) # кто его оставил, пользователь
    text = models.TextField() # сам текст комментария
    when_created = models.DateTimeField(auto_now_add = True) # дата и время когда оставили комментарий
    rating = models.IntegerField(default = 0) # рейтинг комментария, также по умолчанию 0

    def __str__(self): #добавляю для красоты отображения, знаю что необязательно
        return f"Комментарий от {self.user.username}: {self.text[:50]} (рейтинг: {self.rating})"
            
    def like(self): # если ставится лайк то рейтинг увеличивается на 1
        self.rating += 1
        self.save()

    def dislike(self): # если ставится дизлайк то соответственно рейтинг уменьшается на 1
        self.rating -= 1

        self.save()
