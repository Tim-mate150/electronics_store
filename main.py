from app import app
import auth
import shop
import orders
import suppliers
import products
import admin

if __name__ == '__main__':
    app.run(debug=True)