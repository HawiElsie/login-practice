import pymysql

try:
    print("Attempting PyMySQL connection...")
    con = pymysql.connect(
        user='root',
        host='localhost',
        database='login',
        password='EL42622481sie',
        # PyMySQL handles authentication methods like mysql_native_password
        # transparently and typically does not require an 'auth_plugin' parameter.
        # It should just work with the password.
    )
    print("Connection successful from test.py!")
    con.close()
except Exception as e:
    print(f"Connection failed: {e}")