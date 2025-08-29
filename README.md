# BACKEND API FOR THE MARKETPLACE

## DESCRIPTION

Marketplace API offering comprehensive features for managing users, profiles, products, debit cards, shopping carts, and notifications.

## TECHNOLOGIES USED

- FastAPI - Framework  
- MongoDB - NoSQL Database
- motor - Connector for MongoDB
- passlib - Secure Password Hashing
- python-jose - JWT Token Management

## INSTALLING

```bash
git clone git@github.com:Jiehao530/project_marketplace.git
```
```bash
pip install -r requirements.txt
```
## RUN THE PROJECT'S SOURCE CODE

```bash
python main.py
```
OR
```bash
uvicorn main:app --reload
```

## MAIN ENDPOINTS

__Authentication and Users__

- POST /signup: Register a new user

- POST /login: Get a JWT token

- GET /user/{username}: Get authenticated user data

- PATCH /user/{username}: Edit the user's profile

- DELETE /user/{username}: Delete your own account

__Profile__

- GET /profile/{username}: Gets the user's profile

- POST /profile/{username}/follow/{follow_profile}: Follows the user

- GET /profile/{username}/notifications: Gets your notifications

__Products__

- POST /products/upload: Create a new product

- GET /product/{name}: View product details

- POST /product/{name}/add-to-card: Add the product to the shopping cart

__My debit card__

- POST /user/{username}/my-debit-card: Creates a debit card

- GET /user/{username}/my-debit-card: Gets your debit card

- PATCH /user/{username}/my-debit-card: Adds funds to your debit card

__My shopping cart__

- GET /user/{username}/my-shopping-cart: Gets the products in your shopping cart
- DELETE /user/{username}/my-shopping-cart: Deletes the products in your shopping cart
- GET /user/{username}/my-shopping-cart/total-price: Gets the total price of all the products in your shopping cart
- POST /user/{username}/my-shopping-cart/buy: Buys all the products in your shopping cart

## AUTHOR

- [Jiehao530](https://github.com/Jiehao530)