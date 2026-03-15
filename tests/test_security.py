def test_unauthorized_access(test_client):
    """TC-07: 未登录访问保护"""
    test_client.get('/logout', follow_redirects=True)
    # 尝试访问后台
    response = test_client.get('/admin', follow_redirects=True)
    # 应该被重定向回登录页
    assert b"Login" in response.data
    assert b"Admin Dashboard" not in response.data


def test_user_cannot_add_project(login_user):
    """TC-08: 普通用户越权新增项目拦截"""
    # 普通用户尝试 POST 数据到新增项目接口
    response = login_user.post('/add_project', data={
        'title': 'Hacked Project',
        'description': 'Should not exist'
    }, follow_redirects=True)

    # 验证被拦截
    assert b"Access Denied" in response.data
    assert b"Root privileges required" in response.data


def test_user_cannot_delete_project(login_user):
    """TC-09: 普通用户越权删除项目拦截"""
    # 假设 ID 为 1 的项目存在 (即使不存在，权限检查也应优先于404)
    response = login_user.get('/delete_project/1', follow_redirects=True)

    assert b"Access Denied" in response.data
    assert b"sudo rm -rf command failed" in response.data


def test_admin_can_manage_projects(login_admin):
    """TC-11: 管理员权限验证 (正向测试)"""
    # 1. 新增项目
    response = login_admin.post('/add_project', data={
        'title': 'Admin Project',
        'description': 'Official Project',
        'link': 'http://localhost'
    }, follow_redirects=True)
    assert b"Project added successfully" in response.data
    assert b"Admin Project" in response.data


def test_sql_injection_attempt(test_client):
    """TC-13: 简单的 SQL 注入尝试防御"""
    response = test_client.post('/login', data={
        'username': "' OR '1'='1",
        'password': 'password'
    }, follow_redirects=True)

    # 如果注入成功，通常会登录进第一个账号(admin)
    # 这里验证是否依然提示错误，或者停留在登录页
    assert b"Invalid username or password" in response.data
    assert b"ROOT_ACCESS" not in response.data