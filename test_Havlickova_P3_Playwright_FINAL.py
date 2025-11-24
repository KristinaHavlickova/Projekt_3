from playwright.sync_api import Page, sync_playwright
import pytest
import uuid


# testovaná stránka: https://ecommerce-playground.lambdatest.io/


# vytvořit prohlížeče
@pytest.fixture(scope="function")
def page(request):
    with sync_playwright() as p:
        browser_type = getattr(p, request.param)
        browser = browser_type.launch(headless=False, slow_mo=1000)
        page = browser.new_page()
        page.goto("https://www.google.com/")
        yield page
        browser.close()


# unikátní email
@pytest.fixture
def unique_email():
    email = f"testuser+{uuid.uuid4()}@example.com"
    return email


# 1. test: registrovat účet (pozitivní test)
@pytest.mark.parametrize("page", ["chromium", "firefox", "webkit"], indirect=True)
def test_registration_positive(page: Page, unique_email):
    # otevřít stránku
    page.goto("https://ecommerce-playground.lambdatest.io/")

    # najít rolovací tlačítko My account
    my_account = page.locator("#widget-navbar-217834 > ul > li:nth-child(6) > a")
    my_account.hover()

    # vybrat a kliknout Register -> přesměrování na registrační stránku
    register = page.locator("#widget-navbar-217834 > ul > li.nav-item.dropdown.dropdown-hoverable.show > ul > li:nth-child(2) > a")
    register.click()

    # zkontrolovat, že byla url přesměrována
    assert page.url == "https://ecommerce-playground.lambdatest.io/index.php?route=account/register"

    # vyplnit First Name, Last Name, E-Mail, Telephone, Password, Password Confirm
    first_name = "Jane"
    last_name = "Doe"
    telephone = "+420666666666"
    password = "SuperSecretPassword"

    first_name_input = page.locator("#input-firstname")
    last_name_input = page.locator("#input-lastname")
    email_input = page.locator("#input-email")
    telephone_input = page.locator("#input-telephone")
    password_input = page.locator("#input-password")
    password_confirm_input = page.locator("#input-confirm")

    first_name_input.fill(first_name)
    last_name_input.fill(last_name)
    email_input.fill(unique_email)
    telephone_input.fill(telephone)
    password_input.fill(password)
    password_confirm_input.fill(password)

    # nastavit Subscribe na Yes
    subscribe = page.locator("#content > form > fieldset:nth-child(3) > div > div > div:nth-child(1) > label")
    subscribe.click()
    
    # zakliknout I have read and agree to the Privacy Policy
    privacy_policy = page.locator("#content > form > div > div > div > label")
    privacy_policy.click()

    # potvrdit Continue
    continue_button = page.locator("#content > form > div > div > input")
    continue_button.click()

    # stránka se přesměruje - zkontrolovat, že je url sprvná
    assert page.url == "https://ecommerce-playground.lambdatest.io/index.php?route=account/success"


# 2. test: registrovat účet (negativní test)
@pytest.mark.parametrize("page", ["chromium", "firefox", "webkit"], indirect=True)
def test_registration_negative(page: Page):
    # otevřít stránku
    page.goto("https://ecommerce-playground.lambdatest.io/")

    # najít rolovací tlačítko My account
    my_account = page.locator("#widget-navbar-217834 > ul > li:nth-child(6) > a")
    my_account.hover()

    # vybrat a kliknout Register -> přesměrování na registrační stránku
    register = page.locator("#widget-navbar-217834 > ul > li.nav-item.dropdown.dropdown-hoverable.show > ul > li:nth-child(2) > a")
    register.click()

    # zkontrolovat správné přesměrování url
    assert page.url == "https://ecommerce-playground.lambdatest.io/index.php?route=account/register"

    # vyplnit pouze First Name a ostatní položky nechat prázdné
    first_name = "Jane"
    first_name_input = page.locator("#input-firstname")
    first_name_input.fill(first_name)
    
    # zakliknout I have read and agree to the Privacy Policy
    privacy_policy = page.locator("#content > form > div > div > div > label")
    privacy_policy.click()

    # potvrdit Continue
    continue_button = page.locator("#content > form > div > div > input")
    continue_button.click()

    # zkotrolovat, že se formulář neodešle a u povinných položek Last Name, E-Mail, Telephone a Password se zobrazí varování
    assert page.url == "https://ecommerce-playground.lambdatest.io/index.php?route=account/register"
    
    check_last_name = page.locator("#account > div:nth-child(4) > div > div")
    assert check_last_name.inner_text() == "Last Name must be between 1 and 32 characters!"

    check_email = page.locator("#account > div:nth-child(5) > div > div")
    assert check_email.inner_text() == "E-Mail Address does not appear to be valid!"

    chceck_telephone = page.locator("#account > div:nth-child(6) > div > div")
    assert chceck_telephone.inner_text() == "Telephone must be between 3 and 32 characters!"

    chceck_password = page.locator("#content > form > fieldset:nth-child(2) > div:nth-child(2) > div > div")
    assert chceck_password.inner_text() == "Password must be between 4 and 20 characters!"


# 3. test: přidat 2 produkty do porovnání a dostat se na stránku porovnání
@pytest.mark.parametrize("page", ["chromium", "firefox", "webkit"], indirect=True)
def test_compare_products(page: Page):
    # otevřít stránku
    page.goto("https://ecommerce-playground.lambdatest.io/")

    # přidat první produkt - rozkliknout Shop by Category -> Components -> najet na 1. produkt (HTC Touch HD) -> kliknout Compare this Product
    category = page.locator("#entry_217832 > a")
    category.click()

    components = page.locator("#widget-navbar-217841 > ul > li:nth-child(1) > a > div.info > span")
    components.click()

    first_item = page.locator("#mz-product-grid-image-28-212408 > div > div.carousel-item.active > img")
    first_item.hover()

    compare_first_item = page.locator("#entry_212408 > div > div:nth-child(1) > div > div.product-thumb-top > div.product-action > button.btn.btn-compare.compare-28 > i")
    compare_first_item.click()

    # přidat druhý úkol - najet na 2. produkt (Palm Treo Pro) -> kliknout Compare this Product
    second_item = page.locator("#mz-product-grid-image-29-212408 > div > div.carousel-item.active > img")
    second_item.hover()

    compare_second_item = page.locator("#entry_212408 > div > div:nth-child(2) > div > div.product-thumb-top > div.product-action > button.btn.btn-compare.compare-29 > i")
    compare_second_item.click()

    # počkat, než zmizí levitující okna
    page.wait_for_timeout(10000)

    # přejít na stránku porovnání produktů
    comparison_site = page.locator("#entry_217823 > a > span > svg")
    comparison_site.click()

    # zkontrolovat, že se stránka přesměruje na porovnání produktů a že jsou na stránce oba produkty
    assert page.url == "https://ecommerce-playground.lambdatest.io/index.php?route=product/compare"

    products = 0
    find_first_item = page.locator("#content > table > tbody:nth-child(2) > tr:nth-child(1) > td:nth-child(2) > a > strong")
    assert find_first_item.inner_text() == "HTC Touch HD"
    if find_first_item is not None:
        products = products + 1

    find_second_item = page.locator("#content > table > tbody:nth-child(2) > tr:nth-child(1) > td:nth-child(3) > a > strong")
    assert find_second_item.inner_text() == "Palm Treo Pro"
    if find_second_item is not None:
        products = products + 1

    assert products == 2


# 4. test: přidat produkt do košíku a v košíku zvýšit počet ks na 2 a zkontrolovat, že je v košíku správný produkt ve správném množství
@pytest.mark.parametrize("page", ["chromium", "firefox", "webkit"], indirect=True)
def test_add_to_cart(page: Page):
    # otevřít stránku
    page.goto("https://ecommerce-playground.lambdatest.io/")

    # přidat produkt do košíku -> Shop by Category -> Cameras -> Add to Cart u 4. produktu (Nikon D300) -> kliknout košík -> přejít do editace košíku
    category = page.locator("#entry_217832 > a")
    category.click()

    cameras = page.locator("#widget-navbar-217841 > ul > li:nth-child(2) > a > div.info > span")
    cameras.click()

    item = page.locator("#mz-product-grid-image-31-212408 > div > div.carousel-item.active > img")
    item.hover()

    cart_item = page.locator("#entry_212408 > div > div:nth-child(4) > div > div.product-thumb-top > div.product-action > button.btn.btn-cart.cart-31 > i")
    cart_item.click()

    # počkat, než zmizí levitující okno
    page.wait_for_timeout(10000)

    cart_site = page.locator("#entry_217825 > a > div.cart-icon > div")
    cart_site.click()

    edit_cart = page.locator("#entry_217850 > a")
    edit_cart.click()

    # zkontrolovat, že byla stránka přesměrována na správnou url
    assert page.url == "https://ecommerce-playground.lambdatest.io/index.php?route=checkout/cart"

    # zvýšit množství na 2 ks -> obnovit
    quantity = page.locator("#content > form > div > table > tbody > tr > td:nth-child(4) > div > input")
    quantity.fill("2")

    update_quantity = page.locator("#content > form > div > table > tbody > tr > td:nth-child(4) > div > div > button.btn.btn-primary")
    update_quantity.click()

    # zkontrolovat, že jsou v košíku 2 ks vybraného produktu
    changed_quantity = page.locator("#content > form > div > table > tbody > tr > td:nth-child(4) > div > input")
    assert changed_quantity.input_value() == "2"

    success_notification = page.locator("#checkout-cart > div.alert.alert-success.alert-dismissible")
    success_notification = success_notification.inner_text()
    normalzied_notification = ' '.join(success_notification.split())
    assert normalzied_notification == "Success: You have modified your shopping cart! ×"


