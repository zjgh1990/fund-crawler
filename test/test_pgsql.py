import psycopg2 # pip install psycopg2-binary
from psycopg2 import Error

connection = None
cursor = None
try:
    # 建立数据库连接
    connection = psycopg2.connect(
        host="192.168.10.178",  # 数据库地址，本机为localhost
        port=5415,  # PostgreSQL默认端口5432
        user="payroll2",  # 数据库用户名，根据实际情况修改
        password="aabb123",  # 数据库密码，根据实际情况修改
        database="payroll2",  # 要连接的数据库名，根据实际情况修改
        options="-c search_path=er_dbms,public"
    )
except Error as e:
    print("连接PostgreSQL数据库时出错:", e)
    if connection:
        connection.close()

try:
    if connection:
        # 创建游标对象
        cursor = connection.cursor()

        # 查询表中所有内容, 执行SQL出错: relation "reward_plan" does not exist
        cursor.execute("select t.* from reward_plan t where t.is_delete = 0 and t.create_time > '2026-01-01'")  # test_table为表名，根据实际情况修改
        results = cursor.fetchall()
        for row in results:
            print(row)

        # 定义要插入的数据
        # insert_query = "INSERT INTO funds(name, rate, value) VALUES(%s, %s, %s)"
        # data = ('fund_name', '0.56', '10000')
        # cursor.execute(insert_query, data)
        # connection.commit()
        # print("数据插入成功")
except Error as e:
    print("执行SQL出错:", e)
finally:
    # 关闭游标和连接
    if connection:
        cursor.close()
        connection.close()
        print("数据库连接已关闭")
