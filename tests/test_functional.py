def test_home_page(test_client):
    """TC-01: 首页访问检查"""
    response = test_client.get('/')
    assert response.status_code == 200
    assert b"Yuhui Li" in response.data or b"Test Manager" in response.data


def test_register_and_login(test_client):
    """TC-02 & TC-03: 用户注册与登录流程"""
    # 1. 注册
    response = test_client.post('/register', data={
        'username': 'new_user',
        'password': 'secure_pass'
    }, follow_redirects=True)
    assert b"Registration successful" in response.data

    # 2. 登录
    response = test_client.post('/login', data={
        'username': 'new_user',
        'password': 'secure_pass'
    }, follow_redirects=True)
    assert b"USER_SESSION" in response.data  # 检查底部状态栏
    assert b"Logout" in response.data


def test_blog_post_creation(login_user):
    """TC-04: 普通用户发布博客"""
    response = login_user.post('/blog/new', data={
        'title': 'Test Blog Title',
        'content': 'This is a test content for automation.'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Test Blog Title" in response.data


def test_contact_form(test_client):
    """TC-05: 访客提交留言"""
    test_client.get('/logout', follow_redirects=True)  # 确保未登录
    response = test_client.post('/contact', data={
        'name': 'Visitor Bot',
        'email': 'bot@test.com',
        'content': 'Hello from automated test!'
    })
    assert response.status_code == 200
    assert b"Message packet sent successfully" in response.data


def test_admin_login_status(login_admin):
    """TC-06: 管理员登录状态检查"""
    response = login_admin.get('/')
    assert b"ROOT_ACCESS" in response.data
    assert b"SYSTEM MONITORING ACTIVE" in response.data