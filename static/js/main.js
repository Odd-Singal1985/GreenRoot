document.addEventListener("DOMContentLoaded", function () {
    const menuToggle = document.getElementById("menu-toggle");
    const navLinks = document.getElementById("nav-links");
    if (menuToggle && navLinks) {
        menuToggle.addEventListener("click", function () {
            navLinks.classList.toggle("open");
        });
    }

    const toast = document.getElementById("toast");
    const cartCountEl = document.getElementById("cart-count");

    function showToast(message) {
        if (!toast) return;
        toast.textContent = message;
        toast.classList.add("show");
        setTimeout(function () {
            toast.classList.remove("show");
        }, 2200);
    }

    document.querySelectorAll(".add-to-cart-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const productId = btn.getAttribute("data-product-id");
            const formData = new FormData();
            formData.append("product_id", productId);

            fetch("/cart/add", {
                method: "POST",
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                }
            })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (data.ok) {
                    if (cartCountEl) {
                        cartCountEl.textContent = data.cart_count;
                    }
                    showToast(data.message || "Added to cart");
                }
            });
        });
    });
});
