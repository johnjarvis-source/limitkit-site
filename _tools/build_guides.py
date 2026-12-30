"""Build limitkit.com/guides/*.html from the content below.

Run from the site root:  python _tools/build_guides.py .
To add a guide: append a dict to GUIDES (slug, title, nav, desc, summary, minutes, answer, body, faq),
set DATE/DATE_TEXT for new pages only if you also want every page's "Updated" date to change
(or give the new guide its own "date"), run, check, then add the URL to sitemap.xml and llms.txt.
This folder starts with an underscore, so GitHub Pages (Jekyll) doesn't publish it.
"""
import html
import json
import os
import sys

ROOT = sys.argv[1]
OUT = os.path.join(ROOT, "guides")
os.makedirs(OUT, exist_ok=True)
DATE = "2026-12-03"  # default for guides without their own "date"
DATE_TEXT = "3 December 2026"
APP = "https://apps.shopify.com/dropkit"


def app(slug, pos):
    return f"{APP}?utm_source=limitkit.com&amp;utm_medium=website&amp;utm_campaign=guide-{slug}-{pos}"


def yes(t="Checked"):
    return f'<span class="mark yes"><span class="lbl">{t}</span></span>'


def no(t="Not checked"):
    return f'<span class="mark no"><span class="lbl">{t}</span></span>'


def part(t="Partly"):
    return f'<span class="mark part"><span class="lbl">{t}</span></span>'


def table(head_a, head_b, rows):
    body = "\n".join(f"<tr><td>{r[0]}</td><td>{r[1]}</td><td class=\"us\">{r[2]}</td></tr>" for r in rows)
    return f'''<div class="compare-card"><div class="table-scroll"><table class="compare">
<thead><tr><th scope="col">What happens</th><th scope="col">{head_a}</th><th scope="col" class="us"><span>{head_b}</span></th></tr></thead>
<tbody>
{body}
</tbody></table></div></div>'''


def faq(items):
    return '<div class="faq">\n' + "\n".join(
        f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "\n</div>"


def strip(s):
    import re
    return html.unescape(re.sub(r"<[^>]+>", "", s))


GUIDES = []

# ---------------------------------------------------------------- 1
s = "limit-quantity-per-customer-shopify"
GUIDES.append(dict(
    slug=s,
    title="How to limit quantity per customer on Shopify",
    nav="Limit quantity per customer",
    desc="Shopify has no built-in limit on how many one customer can buy across orders. Five ways to cap it, per order, per customer or per household, and what each one misses.",
    summary="Five ways to cap how many one customer can buy, and what each one misses.",
    minutes=6,
    answer="Shopify has no setting that limits how many of a product one customer can buy across their orders. Its add-to-cart limit caps each item per cart, but with one number for the whole store; your theme can cap the quantity box; and B2B buyers can have quantity rules. A limit for one product that holds for every shopper, across orders, has to be checked inside Shopify's checkout, and that check comes from an app that uses Shopify's cart and checkout validation.",
    body=f'''
<h2>First, decide what you're limiting</h2>
<ul>
<li><strong>Per order:</strong> no more than 2 in one cart. The simplest, but a customer can place a second order.</li>
<li><strong>Per customer:</strong> no more than 1 across all of a customer's orders. The store has to know who's buying, so shoppers log in.</li>
<li><strong>Per household:</strong> no more than 1 per delivery address, so a new email address doesn't get a second go. Works for guests too.</li>
<li><strong>Over a period:</strong> 2 a month, say, so regulars can come back later.</li>
</ul>
<p>For limited releases, most stores want per customer or per household. For everyday stock with a supplier cap, per order is often enough.</p>

<h2>Option 1: Shopify's add-to-cart limit</h2>
<p>Shopify has a built-in <strong>Add-to-cart limit</strong>, in <strong>Settings &gt; Checkout &gt; Advanced preferences</strong>. It caps how many of each variant can go in one cart, and it's on by default with a fairly high recommended number (Shopify suggests around 50 for smaller stores).</p>
<p><strong>What it misses:</strong> it's one number for every product in your store, so setting it to 1 for a release would also stop someone buying two of anything else. It counts one cart, not a customer's past orders, and it doesn't apply to products that don't track inventory or keep selling when out of stock. It's a guard against huge carts, not "1 per customer".</p>

<h2>Option 2: a maximum in your theme</h2>
<p>Some themes have a setting for the most a shopper can choose in the quantity box. If yours doesn't, a developer can edit the product template so the quantity input has a <code>max</code> value. It's free, and shoppers see the limit straight away.</p>
<p><strong>What it misses:</strong> it only works on the pages your theme draws. A cart link such as <code>/cart/41234567:5</code>, a script that adds straight to the cart, and a second order all skip it. It's a hint for honest shoppers, not a rule.</p>

<h2>Option 3: cancel over-limit orders by hand</h2>
<p>Put the limit on the product page and in your terms of sale, check orders before you ship, and cancel the extras. It costs nothing, and you'll catch repeat buyers you recognise.</p>
<p><strong>What it misses:</strong> it's slow on a busy launch, it's easy to miss a different email going to the same address, and refunding someone after they've paid is a worse experience than stopping the order at checkout. The stock is also tied up until you cancel.</p>

<h2>Option 4: B2B quantity rules</h2>
<p>If you sell wholesale with Shopify's B2B features, catalogs can set a minimum, maximum and increment for each variant. These apply only to buyers set up as B2B companies, and they cap a single order rather than counting what a buyer has bought before. They don't help with retail customers.</p>

<h2>Option 5: a rule inside checkout</h2>
<p>Shopify lets apps add their own checks to its cart and checkout, using cart and checkout validation (part of Shopify Functions). Every order passes through checkout, however the shopper got there: your theme's buttons, a cart link, Shop Pay, Apple Pay, Google Pay or the Shop app. If the cart breaks the rule, checkout shows a message and won't take payment.</p>
<p>Apps from the Shopify App Store can do this on every plan. If you'd rather build your own, custom apps that use functions need Shopify Plus.</p>
<p>A checkout rule can also count past orders, which is what makes "1 per customer" mean one in total rather than one per cart. To do that it has to know who's buying, so per-customer limits ask shoppers to log in. Per-order and per-household limits work for guests.</p>

{table("Limit in the theme", "Rule in checkout", [
    ("Shopper uses your product page", yes(), yes()),
    ("A cart link with the quantity in the address", no(), yes()),
    ("A script adding straight to the cart", no(), yes()),
    ("Express checkout: Shop Pay, Apple Pay, Google Pay", no("Not reliably"), yes()),
    ("A second order from the same customer", no(), yes("Checked, if they log in")),
    ("The same address with a new email", no(), yes("Checked, with a per-household limit")),
])}

<h2>Setting a limit with LimitKit</h2>
<p>I built LimitKit for my own whisky store's limited releases, so it's the tool I know best. It puts the limit in checkout:</p>
<ol>
<li>Install LimitKit from the Shopify App Store and open <strong>Limits</strong>.</li>
<li>Add a limit and pick the products it covers. Several products can share one limit, such as two colourways of the same release.</li>
<li>Choose how many: per order, per customer across all their orders, per household by delivery address, or a mix.</li>
<li>Optionally, choose a counting period, such as each calendar month, so customers can buy again later.</li>
<li>Turn it on. Checkout now refuses carts over the limit, with a message in your own words.</li>
</ol>
<p>Per-order limits are on the free plan. Per-customer and per-household limits start on Starter ($19 a month, with a 14-day free trial). Counting periods and shared limits are on Pro. <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../limit-per-customer.html">How LimitKit's limits work</a></p>

<h2>Tips that make any limit work better</h2>
<ul>
<li><strong>Say the limit on the product page.</strong> "Limit 1 per customer" before the cart saves arguments later.</li>
<li><strong>Ask customers to make an account before launch day,</strong> not during it. Per-customer limits need a login, and nobody wants to reset a password while stock is selling.</li>
<li><strong>Set inventory to what you're really releasing,</strong> with "Continue selling when out of stock" turned off for the variant.</li>
<li><strong>Test it yourself:</strong> try two in the cart, a cart link, and express checkout on your phone, before you announce the release.</li>
</ul>
''',
    faq=[
        ("Can I limit 1 per customer on Shopify without an app?", "Per order, partly: Shopify's add-to-cart limit caps each item per cart, but with one number for the whole store, and a theme maximum only stops shoppers who use your product page. Across orders, no. Shopify doesn't have a built-in per-customer limit for retail customers, so the options are cancelling extra orders by hand or a checkout rule from an app."),
        ("Do customers need an account for a per-customer limit?", "Yes. The store can only count someone's past orders if it knows who they are, so they log in. Per-order and per-household limits work for guests."),
        ("Does a purchase limit stop bots?", "It caps what each order, customer or household can get, whoever is placing the order. It doesn't detect bots. Someone using many accounts and many delivery addresses can still get more than one, so pair limits with checking orders before you ship."),
        ("Does it work with Shop Pay and Apple Pay?", "A rule inside checkout does, because express checkout goes through Shopify's checkout. A limit that only lives in your theme may not."),
        ("What about Shopify Plus?", "Plus stores can use the same apps, or build their own validation function in a custom app. B2B quantity rules only apply to B2B buyers."),
    ],
))

# ---------------------------------------------------------------- 2
s = "stop-resellers-shopify"
GUIDES.append(dict(
    slug=s,
    title="How to stop resellers buying up limited stock on Shopify",
    nav="Stop resellers and bulk buyers",
    desc="You can't stop every reseller, but you can make sure each person gets a fair share. Six practical steps for Shopify stores selling limited releases.",
    summary="Six practical steps so each person gets a fair share of a limited release.",
    minutes=6,
    answer="You can't stop every reseller, but you can make it hard to take more than a fair share. Put your limit in checkout rather than the theme, count by customer and by household, ask for a login on limited releases, give your real customers first go, and check orders before you ship.",
    body=f'''
<h2>How resellers usually get extra stock</h2>
<ul>
<li>Placing several orders, one item at a time, so a per-order limit never trips.</li>
<li>Using cart links or express checkout, which skip anything that only lives in your theme.</li>
<li>Checking out as a guest with a new email address each time.</li>
<li>Being first: a script, or simply refreshing at the exact opening time.</li>
</ul>
<p>Each step below closes one of those gaps.</p>

<h2>1. Put the limit in checkout, not the theme</h2>
<p>A maximum on the quantity box only applies on your product page. A rule in Shopify's checkout applies to every order, whichever way it arrived. This is the single biggest change. <a href="limit-quantity-per-customer-shopify.html">How to limit quantity per customer</a> compares the options.</p>

<h2>2. Count across orders and households</h2>
<p>A per-order limit of 1 still lets someone place five orders. Count what each customer has bought in total, and for releases that matter, count by delivery address too, so a new email address going to the same house doesn't get a second go.</p>
<p>Be realistic: a household limit stops the common case, not every case. A typo in the address or a friend's address can still get through.</p>

<h2>3. Ask for a login on limited releases</h2>
<p>A guest checkout is anonymous, so the store can't count it against anyone's past orders. Asking shoppers to log in for limited products ties each order to a person. Tell your customers well before launch day so they can set up an account in advance.</p>

<h2>4. Give your real customers first go</h2>
<p>Resellers turn up for the drop. Your regulars are already on your list. Two ways to put them first:</p>
<ul>
<li><strong>Members early access:</strong> customers with a tag, such as subscribers or loyalty members, can buy an hour or a day before everyone else. See <a href="members-early-access-shopify.html">how to give members early access</a>.</li>
<li><strong>A waitlist:</strong> people sign up on the product page and hear first when it goes on sale.</li>
</ul>

<h2>5. Check orders before you ship</h2>
<p>Write your limit into your terms of sale ("limit 1 per household; we'll cancel orders over the limit"), so cancelling is fair and expected. Then, before you fulfil, look for the same address, name or payment details on several orders, and check Shopify's fraud analysis on anything that looks off. Cancel and refund the extras.</p>

<h2>6. For the most hyped releases, consider a ballot</h2>
<p>When demand is many times your stock, a first-come, first-served drop rewards whoever is fastest. Some stores run a draw instead: people enter over a few days, you pick winners, and only winners can buy. It's more work, but it takes speed out of it.</p>

<h2>What doesn't work well</h2>
<ul>
<li><strong>Hiding the quantity box.</strong> Shoppers who skip your product page never see it.</li>
<li><strong>Keeping the product hidden until the minute it opens.</strong> It stops browsing, not buying, and you lose the build-up and sign-ups. See <a href="launch-product-at-set-time-shopify.html">how to launch at a set time</a>.</li>
<li><strong>Promising it "stops bots".</strong> Limits cap what each person can get; they don't detect automated shoppers. Say what your rule actually does.</li>
</ul>

<div class="aside">
<p><strong>Doing this with LimitKit.</strong> I built LimitKit for the limited releases at my own whisky store. It checks per-order, per-customer and per-household limits in Shopify's checkout, runs timed drops with members early access and a waitlist, and lists orders over a limit for you to review. There's a free plan. <a href="{app(s, "aside")}">LimitKit on the Shopify App Store</a></p>
</div>
''',
    faq=[
        ("Is it legal to cancel orders over my limit?", "Generally, a store can decline or cancel orders under its own terms of sale, and refund the payment. Put the limit in your terms and on the product page so customers know before they buy. If you're unsure about your country's consumer law, check with a local adviser."),
        ("Can I block a known reseller?", "You can cancel their orders and add a note to their customer record so you spot them next time. A determined reseller can use a new email and address, so household limits and a login requirement do more over time than watching one account."),
        ("Will a limit annoy normal customers?", "Most customers like a fair limit on a limited release, because it gives them a real chance. Say it clearly on the product page and keep the checkout message friendly."),
        ("Does Shopify have reseller protection built in?", "Shopify has fraud analysis on orders, bot protection on checkout, and a store-wide add-to-cart limit that caps each item per cart. There isn't a built-in per-customer or per-product purchase limit for retail stores. Those come from your theme, by hand, or from an app."),
    ],
))

# ---------------------------------------------------------------- 3
s = "launch-product-at-set-time-shopify"
GUIDES.append(dict(
    slug=s,
    title="How to launch a product at a set time on Shopify",
    nav="Launch a product at a set time",
    desc="Schedule a Shopify product to go on sale at an exact time: scheduled publishing, the sold-out trick, Launchpad, or a live page that can't be bought until opening.",
    summary="Scheduled publishing, the sold-out trick, Launchpad, or a live page locked until opening.",
    minutes=5,
    answer="Shopify can schedule a product to publish on your online store at a date and time, which is fine for a quiet release. For a drop people are waiting for, you usually want the product page live beforehand, with the opening time, a countdown and a way to sign up, and buying blocked until the moment. That takes a rule in checkout, from an app.",
    body=f'''
<h2>Option 1: schedule publishing (built in)</h2>
<p>In the product's <strong>Publishing</strong> section you can set a date and time for it to appear on your online store. A few things to know:</p>
<ul>
<li>The product must be <strong>Active</strong>. A product still in draft at that time won't publish.</li>
<li>Times use your store's time zone, set in <strong>Settings &gt; General</strong>. Check it before you pick the time.</li>
<li>Collections can be scheduled too, so a "New release" collection can appear at the same moment.</li>
</ul>
<p><strong>What it misses:</strong> until it publishes, the product page doesn't exist. There's nothing to share on social media, no link for your email, no countdown and no way for people to sign up. Search engines can't find it either.</p>

<h2>Option 2: publish it sold out, then add stock</h2>
<p>Publish the product with zero stock and "Continue selling when out of stock" turned off. The page is live and shareable; at opening time you add the real stock.</p>
<p><strong>What it misses:</strong> someone has to add the stock at the exact minute. Until then the page says "Sold out", which reads like people missed it, and any back-in-stock alerts may fire the moment stock appears, before your announcement.</p>

<h2>Option 3: Launchpad (Shopify Plus)</h2>
<p>Plus stores can use Shopify's Launchpad app to schedule product publishing, along with theme changes and discounts, for a sales event. It's still scheduling when products appear, so the page isn't there to build interest beforehand.</p>

<h2>Option 4: a live page that can't be bought until opening</h2>
<p>Keep the product published so you can share it, and lock it at checkout until the opening time. The product page shows when it opens, with a countdown, and can collect sign-ups. At opening, it can be bought, with nobody needing to be awake to flip a switch.</p>
<p>Because the lock is in Shopify's cart and checkout, a cart link or express checkout can't get in early either. You can also give members an earlier opening time and set a purchase limit for the same release.</p>

{table("Scheduled publishing", "Live page, locked at checkout", [
    ("Product page to share before launch", no("No"), yes("Yes")),
    ("Countdown and sign-ups before launch", no("No"), yes("Yes")),
    ("Buying blocked until the opening time", yes("Yes"), yes("Yes")),
    ("Members can buy first", no("No"), yes("Yes")),
    ("Purchase limit for the release", no("No"), yes("Yes")),
    ("Cost", "Free, built in", "An app"),
])}

<h2>Running a timed drop with LimitKit</h2>
<p>I built LimitKit to run the releases at my own whisky store. To set up a drop:</p>
<ol>
<li>Install LimitKit and add a drop. Pick the products and the opening time, in your store's time zone.</li>
<li>Optionally add a members time before it, for customers with a tag you choose, and a limit per customer.</li>
<li>Add LimitKit's block to your product page in the theme editor. It shows the opening time in the shopper's own time zone, a countdown, and a waitlist sign-up if you turn it on.</li>
</ol>
<p>The free plan covers up to 2 active drops. Members early access and the waitlist start on Starter. <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../product-drops.html">How LimitKit's drops work</a></p>

<h2>Before any timed launch</h2>
<ul>
<li>Double-check the store's time zone, and write the time with its zone in your announcements.</li>
<li>Set inventory to what you're releasing, and turn off "Continue selling when out of stock".</li>
<li>Test it on a cheap test product first: before the time, at the time, and with express checkout on your phone.</li>
<li>Have the sold-out message and "what's next" ready. See the <a href="limited-release-checklist-shopify.html">limited release checklist</a>.</li>
</ul>
''',
    faq=[
        ("Can I schedule a product to go live on Shopify?", "Yes. Set a publishing date and time in the product's Publishing section. The product must be Active, and the time uses your store's time zone."),
        ("Can people buy a product before its scheduled publishing time?", "A product that isn't published to your online store can't be bought there. The trade-off is that the page doesn't exist until then, so there's nothing to share or sign up to."),
        ("How do I show a countdown on a Shopify product page?", "Some themes have a countdown section, and apps can add one as a theme block. A countdown on its own doesn't stop buying, so pair it with scheduled publishing or a checkout lock."),
        ("What time zone does Shopify use for scheduled products?", "Your store's time zone, from Settings > General. Shoppers in other time zones will see whatever time you write, so include the zone in announcements."),
    ],
))

# ---------------------------------------------------------------- 4
s = "members-early-access-shopify"
GUIDES.append(dict(
    slug=s,
    title="How to give members early access on Shopify",
    nav="Members early access",
    desc="Let loyalty members, subscribers or VIPs buy a release before everyone else on Shopify: tag them, have them log in, and check the tag at checkout.",
    summary="Tag your members, have them log in, and check the tag at checkout.",
    minutes=5,
    answer="Tag your members' customer accounts, have them log in, and check the tag in checkout during the early window. Hiding a product or sending a secret link isn't access control: anyone with the link, or a cart link, can still buy.",
    body=f'''
<h2>Step 1: decide who counts as a member</h2>
<p>On Shopify, the practical way to mark members is a <strong>customer tag</strong>, such as <code>vip</code> or <code>club</code>. Tags can come from:</p>
<ul>
<li>A subscription or membership app that tags subscribers.</li>
<li>A loyalty program that tags customers at a tier.</li>
<li>Shopify Flow, which can add a tag when something happens, such as a customer's total spend passing an amount.</li>
<li>You, by hand or by importing a customer CSV.</li>
</ul>
<p>Members need a customer account and must be logged in, because a guest checkout can't be matched to a tag.</p>

<h2>Step 2: decide what early access means</h2>
<ul>
<li><strong>Members first:</strong> members can buy from, say, 9:00 am, everyone else from 10:00 am. The most common setup.</li>
<li><strong>Members only:</strong> only tagged customers can ever buy it. Good for club bottlings and member editions.</li>
<li><strong>Members first, with a limit:</strong> early access plus 1 per member, so the first hour doesn't empty the shelf.</li>
</ul>

<h2>Ways stores try to do it, and what they miss</h2>
<h3>A secret link</h3>
<p>Leave the product out of your collections and search, and email the link to members. Easy, but links get shared, and anyone with it can buy.</p>
<h3>A members-only discount code</h3>
<p>It gives members a better price, not earlier access. Everyone else can still buy at full price.</p>
<h3>Hiding the product in the theme</h3>
<p>A developer can show a product page only to logged-in customers with a tag, using the theme's Liquid. Non-members don't see it, but a cart link or a script can still add it to the cart, because the theme isn't involved.</p>
<h3>B2B catalogs</h3>
<p>Shopify's B2B features can limit which products a company buyer sees. They're built for wholesale accounts, not consumer members.</p>

<h2>The reliable way: check the tag at checkout</h2>
<p>A rule inside Shopify's checkout can look at the logged-in customer's tags and refuse the order if they aren't a member yet. It holds whichever way the order arrives: your theme, a cart link, express checkout or the Shop app. At the public time, the rule steps aside for everyone.</p>

<h2>Members early access with LimitKit</h2>
<p>I built LimitKit for the member releases at my own whisky store. You tell it which customer tags count as members, then give a drop a members time and an everyone time, or make it members only. Non-members see when it opens to them, and guests are asked to log in at checkout.</p>
<p>Members early access starts on Starter ($19 a month, with a 14-day free trial), with one set of member tags. On Pro each release can have its own tags. <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../members-early-access.html">How LimitKit's early access works</a></p>

<h2>Tips</h2>
<ul>
<li>Email members the exact time, with the time zone, and remind them to log in before it starts.</li>
<li>Test with two accounts, one tagged and one not, before you announce.</li>
<li>Give the early window long enough for members in other time zones: an hour is common, a day is generous.</li>
<li>Tell non-members how to join. Early access is one of the best reasons to sign up.</li>
</ul>
''',
    faq=[
        ("Can Shopify restrict products to certain customers?", "Not for retail customers out of the box. A theme can hide pages from customers without a tag, and B2B catalogs can limit what company buyers see. To stop non-members actually buying, the check needs to be in checkout, which an app can add."),
        ("Do members need to log in?", "Yes. A customer can only be matched to their tag once they're logged in. Guests can't be recognised as members."),
        ("Where do customer tags come from?", "From membership, subscription or loyalty apps, from Shopify Flow, or added by hand or by CSV import in Shopify's customer list."),
        ("Can I give early access to newsletter subscribers?", "Yes, if they have customer accounts with a tag. Shopify can tag customers who sign up through some forms, or you can tag your subscriber list by import or with Flow."),
    ],
))

# ---------------------------------------------------------------- 5
s = "limited-release-checklist-shopify"
GUIDES.append(dict(
    slug=s,
    title="Limited release checklist for Shopify stores",
    nav="Limited release checklist",
    desc="A practical checklist for a limited product release on Shopify: two weeks out, the day before, opening time and after, so launch day goes smoothly.",
    summary="What to check two weeks out, the day before, at opening and after.",
    minutes=5,
    answer="Two weeks out, set the product, stock, limit and opening time, and tell people. The day before, test the whole thing on your phone. At opening, watch orders and don't edit the product. Afterwards, check orders against your limit before you ship, and tell the people who missed out what's next.",
    body=f'''
<h2>Two weeks before</h2>
<ul class="checks">
<li><strong>Product ready:</strong> photos, description, price, weight and SKU. Set it to Active.</li>
<li><strong>Stock:</strong> inventory set to what you're releasing, tracked, with "Continue selling when out of stock" turned off on every variant.</li>
<li><strong>Opening time:</strong> chosen in your store's time zone (check <strong>Settings &gt; General</strong>). Pick a time your customers are awake, not just you.</li>
<li><strong>Limit:</strong> decide per order, per customer or per household, and put it on the product page: "Limit 1 per customer." See <a href="limit-quantity-per-customer-shopify.html">how to limit quantity per customer</a>.</li>
<li><strong>Members:</strong> if members get first go, make sure they're tagged and know when. See <a href="members-early-access-shopify.html">members early access</a>.</li>
<li><strong>Terms:</strong> add a line to your terms of sale about limits and cancelling orders over them.</li>
<li><strong>Tell people:</strong> the time with its zone, the limit, and whether they need an account. Share the product page if it's live, and collect sign-ups.</li>
</ul>

<h2>The day before</h2>
<ul class="checks">
<li><strong>Test the lock:</strong> before opening, try to buy from the product page, from a cart link and with express checkout on your phone. All three should be refused.</li>
<li><strong>Test the limit:</strong> try one more than the limit, and a second order from the same account.</li>
<li><strong>Test a real order</strong> on a cheap test product with the same settings, using Shopify Payments test mode or a 100% discount code, then cancel it.</li>
<li><strong>Shipping and tax:</strong> check rates for the product's weight and the countries you ship to.</li>
<li><strong>Logins:</strong> remind customers to log in, or reset their password, before opening, not during it.</li>
<li><strong>Sold-out plan:</strong> write the "sold out, here's what's next" message and email now, while it's calm.</li>
</ul>

<h2>At opening</h2>
<ul class="checks">
<li><strong>Don't edit the product</strong> during the rush. Changing variants or prices mid-launch confuses carts that are already open.</li>
<li><strong>Watch orders</strong> and stock in Shopify admin. Note anything odd rather than fixing it live.</li>
<li><strong>Answer questions</strong> on email and social with one prepared reply: the time, the limit, the login.</li>
<li><strong>When it sells out,</strong> post the sold-out message, and point people to the waitlist or next release.</li>
</ul>

<h2>After the release</h2>
<ul class="checks">
<li><strong>Check orders before you ship:</strong> the same address, name or payment details on several orders. Cancel and refund anything over your limit, under your terms.</li>
<li><strong>Look at the numbers:</strong> how fast it sold, how many people signed up versus bought, and how many orders you cancelled.</li>
<li><strong>Thank buyers,</strong> and tell everyone who missed out when the next release is.</li>
<li><strong>Write down what you'd change</strong> while you remember it.</li>
</ul>

<div class="aside">
<p><strong>Doing this with LimitKit.</strong> I built LimitKit to run the releases at my own whisky store. It locks products until opening time at checkout, shows the time and a countdown on the product page, gives members first go, enforces per-customer and per-household limits, collects a waitlist, and shows units, revenue and sell-through for each drop. There's a free plan. <a href="{app(s, "aside")}">LimitKit on the Shopify App Store</a></p>
</div>
''',
    faq=[
        ("How far ahead should I announce a limited release?", "One to two weeks is common: long enough for people to plan and make an account, short enough to keep interest. Remind them the day before and an hour before."),
        ("Should I turn off 'Continue selling when out of stock'?", "Yes, for a limited release. If it's on, Shopify keeps taking orders after stock reaches zero, and you'll oversell."),
        ("How do I test a release without real money?", "Use Shopify Payments test mode, or a 100% discount code on a cheap test product with the same settings, then cancel the test order."),
        ("What time should a release open?", "When your customers are awake and free, usually a weekday morning or evening in their time zone. If customers are spread across time zones, members early access gives some of them a fairer window."),
    ],
))

# ---------------------------------------------------------------- 6
s = "one-per-household-limit-shopify"
GUIDES.append(dict(
    slug=s,
    date="2026-12-10",
    title="How to set a one per household limit on Shopify",
    nav="One per household",
    desc="Shopify has no built-in one per household limit. Three ways stores enforce it: cancelling by hand, requiring accounts, or checking the delivery address in checkout.",
    summary="Three ways to hold a limit to one per delivery address, and what each one misses.",
    minutes=5,
    answer="Shopify has no setting for one per household. A per-customer limit counts by account, so a second email address gets a second go. To hold a limit to a household, something has to compare delivery addresses: you, by checking orders before you ship and cancelling the extras, or a rule inside Shopify's checkout, from an app, that refuses a second order to the same address before it's paid for.",
    body=f'''
<h2>Why "one per customer" isn't one per household</h2>
<p>To Shopify, a customer is an email address or an account. One person with two email addresses is two customers, and a guest checkout is nobody in particular. So a limit that counts by customer stops the honest repeat order and not much else.</p>
<p>The delivery address is harder to change. Whoever places the order, the parcel still has to arrive somewhere, which is why stores selling limited releases write "one per household" rather than "one per customer".</p>

<h2>Option 1: say it, then cancel by hand</h2>
<p>Put the limit on the product page and in your terms of sale: "Limit 1 per household. Orders over the limit will be cancelled and refunded." After the release, before you ship anything:</p>
<ol>
<li>In <strong>Orders</strong>, filter to the product, or export the release's orders to a CSV.</li>
<li>Sort by shipping address, then by surname.</li>
<li>Look for the same address under different names or emails, and for near-misses such as "Unit 2/14" and "2/14".</li>
<li>Cancel and refund the later orders, with a short, polite note that points to the limit.</li>
</ol>
<p><strong>What it misses:</strong> a careful check catches most of it, but it's slow, and it happens after the stock has sold. Every order you cancel is a bottle or a box that a waiting customer could have bought at launch, and you now have to put it back on sale. Refunding someone is also a worse experience than telling them at checkout.</p>

<h2>Option 2: require an account and limit per customer</h2>
<p>Asking shoppers to log in, with a per-customer limit checked in checkout, stops repeat orders from the same account. See <a href="limit-quantity-per-customer-shopify.html">how to limit quantity per customer</a>.</p>
<p><strong>What it misses:</strong> the household. A partner's account, or a second account with another email, counts as a new customer. It narrows the gap without closing it.</p>

<h2>Option 3: check the delivery address in checkout</h2>
<p>Shopify lets apps add their own checks to its cart and checkout (cart and checkout validation, part of Shopify Functions). A household rule looks at the delivery address the shopper has entered and at what has already been ordered to that address. If the address has had its share, checkout says so and won't take payment.</p>
<p>Because it works from the address, it covers guests as well as logged-in customers, and nobody needs an account. Apps from the Shopify App Store can do this on every Shopify plan; building your own validation in a custom app needs Shopify Plus.</p>

{table("Per-customer limit", "Per-household limit", [
    ("The same account orders again", yes(), yes()),
    ("A new email, same delivery address", no(), yes()),
    ("A guest order to the same address", no(), yes()),
    ("A partner's account at the same address", no(), yes()),
    ("A friend's or work address", no(), no()),
    ("Shoppers need to log in", "Yes", "No"),
])}

<h2>What no household limit can do</h2>
<ul>
<li><strong>A different address is a different household.</strong> A friend's place, a workplace or a parcel locker all count as somewhere new.</li>
<li><strong>Addresses can be written many ways.</strong> A made-up unit number or a deliberate misspelling may not match. Checking orders before you ship still catches these.</li>
<li><strong>Shared addresses are one household.</strong> Flatmates, a student residence or an office at one street address share the limit. Decide how you'll handle the email from the second flatmate before it arrives.</li>
<li><strong>Pickup orders have no delivery address.</strong> If you offer local pickup on a limited release, check those orders yourself.</li>
<li><strong>Gifts.</strong> Someone buying one for themselves and one sent to a relative is two addresses, and most stores are happy with that.</li>
</ul>
<p>A household limit stops the common case, which is the same person coming back with another email. It isn't a guarantee, so keep the line in your terms that lets you cancel.</p>

<h2>One per household with LimitKit</h2>
<p>I built LimitKit for the limited releases at my own whisky store, where "one bottle per household" is the usual rule.</p>
<ol>
<li>Install LimitKit from the Shopify App Store and open <strong>Limits</strong>.</li>
<li>Add a limit, pick the products, and set how many per household. You can set a per-order or per-customer number on the same limit.</li>
<li>Turn it on. Checkout compares the delivery address with earlier orders of those products and refuses the cart if the household is over, with a message in your own words.</li>
</ol>
<p>LimitKit keeps only a one-way fingerprint of each address, not the address itself. Orders for local pickup aren't counted by household. Per-household limits start on Starter ($19 a month, with a 14-day free trial); per-order limits are on the free plan. <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../limit-per-customer.html">How LimitKit's limits work</a></p>

<h2>Wording that saves arguments</h2>
<ul>
<li><strong>On the product page:</strong> "Limit 1 per household, so more people get a chance."</li>
<li><strong>In your terms:</strong> "Limits apply per delivery address. We may cancel and refund orders over the limit."</li>
<li><strong>In the checkout message:</strong> say what happened and what they can do, such as "This release is limited to 1 per household, and an order has already gone to this address."</li>
</ul>
<p>For the rest of launch day, see the <a href="limited-release-checklist-shopify.html">limited release checklist</a> and <a href="stop-resellers-shopify.html">how to stop resellers buying up limited stock</a>.</p>
''',
    faq=[
        ("Does Shopify have a one per household setting?", "No. Shopify's built-in add-to-cart limit caps each item per cart, with one number for the whole store. It doesn't look at delivery addresses or past orders. A household limit comes from checking orders by hand or from an app that adds a rule to checkout."),
        ("Does a household limit work for guest checkout?", "Yes. It works from the delivery address, so the shopper doesn't need an account. That's the main difference from a per-customer limit, which needs a login."),
        ("What about flats, offices and student housing?", "Everyone at the same street address and unit shares the limit. Separate unit numbers are separate addresses. For buildings where many people share one address, expect the odd email and decide in advance whether you'll make exceptions by hand."),
        ("Can someone get around a household limit?", "Yes, by sending the order to a different address or writing the address differently. It stops the common case of the same person returning with a new email. Keep a line in your terms that lets you cancel orders over the limit, and look over orders before you ship."),
        ("Should I use per customer or per household?", "Per household, if the release is scarce and you're happy for guests to buy. Per customer, if your shoppers already have accounts and you only need to stop repeat orders. Many stores set both on the same release."),
    ],
))


# ---------------------------------------------------------------- 7
s = "test-purchase-limit-shopify"
GUIDES.append(dict(
    slug=s,
    date="2026-12-17",
    title="How to test a purchase limit on Shopify before it goes live",
    nav="Test a limit",
    desc="Test a Shopify purchase limit the way a determined shopper would: a hidden test product, then the quantity box, the cart, a cart link and a second order.",
    summary="A hidden test product and six checks to run before a limit meets real customers.",
    minutes=5,
    answer="Put the limit on a hidden test product first, then try to break it the way a keen shopper would: the quantity box, the cart page, a cart link that skips the product page, the Buy it now button and, for a per-customer limit, a second order. If more than the limit reaches the payment step in any of them, the limit is only a hint. Then read the message shoppers get, because a limit that works but explains itself badly still loses the sale.",
    body=f'''
<h2>Why test at all</h2>
<p>A limit that fails does it quietly. You find out after the release, when one customer has six of something you meant to spread across six people. And a limit that's stricter than you meant turns away shoppers you wanted. Fifteen minutes on a test product finds both before launch day.</p>

<h2>Step 1: make a test product nobody will find</h2>
<ol>
<li>In <strong>Products</strong>, add a product called something like "Test product, do not buy", with a low price and a few units of tracked stock.</li>
<li>Set its status to <strong>Unlisted</strong>. An unlisted product stays out of your collections and search, but anyone with the link can open it and buy it. That's what you want for a test.</li>
<li>Put your limit on it, whichever way you plan to use on the real release: Shopify's add-to-cart limit, a maximum in your theme, or an app.</li>
</ol>
<p>Test on a product set up like the real one. If the release will have three sizes, give the test product three variants, because some limits count each variant separately.</p>

<h2>Step 2: try to get past it</h2>
<p>Open the test product in a private browser window, so you're a stranger to your own store, and work down the list. For each one, note whether you were stopped, where, and what the message said.</p>
<ol>
<li><strong>The quantity box.</strong> Ask for one more than the limit on the product page.</li>
<li><strong>Add twice.</strong> Add the allowed number, go back to the product and add it again. Then try raising the quantity on the cart page.</li>
<li><strong>Across variants.</strong> If the limit is meant to cover the whole product, add the allowed number of one size and then another size.</li>
<li><strong>A cart link.</strong> Shopify builds a cart from a link such as <code>/cart/41234567:5</code>, where the first number is the variant ID and the second is the quantity. It never loads your product page, so anything that lives only in the theme is skipped. To find the variant ID, add <code>.js</code> to the end of the product page address and look for the <code>id</code> under <code>variants</code>.</li>
<li><strong>Buy it now and the express buttons.</strong> These go straight to checkout without stopping at your cart page. Go as far as the payment step and check the quantity there. You don't need to pay.</li>
<li><strong>A second order.</strong> For a per-customer or per-household limit, place one order, then come back and try again: logged in as the same customer, as a guest with a different email, and to the same delivery address. To place test orders without real money, use Shopify Payments test mode, or a 100% discount code on the test product. Real cards don't work while test mode is on, so turn it off straight after.</li>
</ol>

<h2>Step 3: read the results</h2>
<ul>
<li><strong>Stopped in tests 1 and 2 only.</strong> The limit lives in your theme. It guides honest shoppers and stops nobody who has seen a cart link.</li>
<li><strong>Stopped in tests 1 to 5, but the second order went through.</strong> You have a per-order limit. That's fine if it's what you meant. It doesn't stop someone ordering again ten minutes later.</li>
<li><strong>Stopped everywhere, but the message is vague.</strong> Something like "Some items are no longer available" sends shoppers to your inbox. Change the wording so it says what the limit is and what they can do.</li>
<li><strong>Stopped when it shouldn't be.</strong> Try an ordinary order under the limit, too. A rule that turns away an honest first order costs you more than the one it was meant to catch.</li>
</ul>

<h2>Step 4: check what shoppers see before they hit the limit</h2>
<p>The best outcome is that nobody is surprised. Look at the test product page as a shopper: does it say "Limit 2 per customer" near the price or the button? If the only place the limit shows up is an error at checkout, add a line to the product description. See <a href="limit-quantity-per-customer-shopify.html">how to limit quantity per customer</a> for the ways a limit can be set, and what each one covers.</p>

<h2>Clean up</h2>
<ul>
<li>Cancel and refund any test orders, and restock them, so your reports stay honest.</li>
<li>Turn off test mode or delete the 100% discount code.</li>
<li>Delete the test product or set it to Draft.</li>
<li>Delete test customers you made, so they don't end up on a mailing list.</li>
</ul>

<h2>Testing a limit with LimitKit</h2>
<p>I built LimitKit for the limited releases at my own whisky store. A limit in LimitKit works at checkout as soon as you save it, so there's a safe way to try one first.</p>
<ol>
<li>Install LimitKit from the Shopify App Store and open <strong>Limits</strong>.</li>
<li>Choose <strong>Try on a test product</strong>. LimitKit makes a hidden (unlisted) test product with a limit of 1 per order. Your real products and limits aren't touched.</li>
<li>Open the test product's link and try to add two. The page shows the limit, and the cart refuses the second one with a message.</li>
<li>When you're done, delete the test limit. The test product is deleted with it.</li>
</ol>
<p>The test works on every plan. Per-order limits are on the free plan; per-customer and per-household limits start on Starter ($19 a month, with a 14-day free trial), and are worth running through step 2 on a test product of your own before a release. <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../limit-per-customer.html">How LimitKit's limits work</a></p>
<p>For the rest of launch day, see the <a href="limited-release-checklist-shopify.html">limited release checklist</a> and <a href="one-per-household-limit-shopify.html">how to set a one per household limit</a>.</p>
''',
    faq=[
        ("How do I test a purchase limit without customers seeing it?", "Put the limit on a test product with the Unlisted status. It stays out of collections and search, and only people with its link can open it. Delete it, or set it to Draft, when you've finished."),
        ("What is a Shopify cart link, and why test with one?", "A cart link (also called a cart permalink) is an address such as /cart/41234567:5 that builds a cart with a chosen variant and quantity. It never loads the product page, so a limit that lives only in the theme doesn't apply. It's the quickest way to tell a real limit from a hint."),
        ("Do I have to place a real order to test a limit?", "Not for a per-order limit: getting to the payment step is enough to see whether the quantity was allowed. For a per-customer or per-household limit you need one finished order to count against, so use Shopify Payments test mode or a 100% discount code, then cancel the order."),
        ("My limit works on the product page but not with a cart link. Why?", "The limit is in your theme, which only controls the pages it draws. To hold everywhere, the rule has to be checked by Shopify itself, in the cart and checkout, which is what Shopify's add-to-cart limit and checkout validation apps do."),
        ("How often should I retest?", "Before each big release, and after changing your theme or adding an app that touches the cart. It takes a few minutes once the test product exists."),
    ],
))


# ---------------------------------------------------------------- 8
s = "limit-discount-code-one-per-customer-shopify"
GUIDES.append(dict(
    slug=s,
    date="2026-12-24",
    title="How to limit a discount code to one use per customer on Shopify",
    nav="One use per discount code",
    desc="Shopify can limit a discount code to one use per customer, but it only knows the email or phone. What the setting misses, and how to make a welcome code hard to reuse.",
    summary="What Shopify's one-per-customer tick box covers, how people get around it, and the free fixes to try first.",
    minutes=5,
    answer="Open the discount code in Shopify and, under Maximum discount uses, tick the one use per customer option. Shopify recognises the customer by email address or phone number, so the same person can use the code again with a new email. You can't close that gap completely with Shopify's own settings, but sending the code by email, restricting who is eligible and setting a minimum spend remove most of the reason to try.",
    body=f'''
<h2>Set the limit in Shopify</h2>
<ol>
<li>In your Shopify admin, open <strong>Discounts</strong> and create a discount code, or open one you already have.</li>
<li>Find <strong>Maximum discount uses</strong> and tick the option that limits it to one use per customer.</li>
<li>If the offer should also run out, tick <strong>Limit number of times this discount can be used in total</strong> and enter a number. The two work together: 200 uses in total, one each.</li>
<li>Save, then test it. Place an order with the code and try the same code again with the same email.</li>
</ol>
<p>This is a setting for discount codes. Shopify's instructions for automatic discounts don't include a limit on uses, so if one use each matters, use a code.</p>

<h2>What the setting misses</h2>
<ul>
<li><strong>A new email address.</strong> Shopify tracks the email or phone number used at checkout. A different email with no matching phone number looks like a different customer.</li>
<li><strong>A code you delete and make again.</strong> Uses are counted for that one discount. Make a duplicate, and everyone who used the first can use the second. Renaming a code, or turning it off and on, keeps its history, so edit the code you have.</li>
<li><strong>People who have bought before.</strong> One use per customer isn't the same as first order only. A regular who never used your welcome code can still use it.</li>
<li><strong>How many they buy.</strong> The limit counts uses of the code, not items. One customer can put ten in the cart and use the code once.</li>
</ul>

<h2>Fix 1: keep a welcome code for first orders</h2>
<p>Under the discount's customer eligibility, choose customer segments instead of all customers, and pick a segment of people who haven't ordered. In <strong>Customers</strong>, create a segment with this filter:</p>
<p><code>email_subscription_status = 'SUBSCRIBED' AND number_of_orders = 0</code></p>
<p>There's a catch. Someone who has never given you their details has no customer profile yet, so they aren't in any segment, and the code won't work on their first visit. This suits a code you email to people after they sign up. It doesn't suit a code printed on a flyer. If your signup form comes from a separate app, check that it adds people to your Shopify customer list.</p>

<h2>Fix 2: make the code harder to collect</h2>
<ul>
<li><strong>Email the code instead of showing it on screen.</strong> If the popup reveals the code straight away, any made-up address will do. If it's emailed, they need an inbox they can open.</li>
<li><strong>Ask people to confirm their address first.</strong> Double opt-in adds one more step for someone collecting codes, and keeps mistyped addresses off your list. You'll lose a few real signups too.</li>
<li><strong>Give each person their own code.</strong> Many email apps can create a single-use code for each subscriber. It can't be shared or posted on a coupon site, though a second email address still earns a second code.</li>
</ul>

<h2>Fix 3: make it less worth the trouble</h2>
<ul>
<li><strong>Set a minimum spend.</strong> Splitting one order into three small ones stops paying off. Shopify counts product prices only, not shipping or tax.</li>
<li><strong>Change the offer.</strong> Free shipping on a first order is worth less to someone placing five orders than a percentage off each one.</li>
<li><strong>Leave scarce products out.</strong> Apply the code to the collections you want to promote, and keep limited releases off that list. They'll sell without a discount.</li>
</ul>

<h2>Check how big the problem is first</h2>
<p>Before you add anything strict, look at the orders that used the code and count how many went to an address you'd already shipped to. If it's two or three in a hundred, a stricter rule may cost you more in annoyed first-time buyers than it saves. Couples, flatmates and offices share addresses honestly.</p>
<p>If the number is high, there are apps on the Shopify App Store that compare a shopper's name, address and phone with past orders when a code is used. Ask how they treat two people at one address before you pick one.</p>

<h2>If the real problem is the product, limit the product</h2>
<p>Sometimes the code isn't what needs limiting. If you're selling one item at a very low price to bring people in, or a release that people buy to resell, what matters is how many each person takes home. That's a purchase limit, not a discount limit.</p>
<p>I built LimitKit for that job at my own whisky store. To be clear about what it does: it doesn't count or block discount codes. It limits how many of a product each order, customer or household can buy, and Shopify checks that in the cart and at checkout, whatever code is used. A per-household limit goes by the delivery address, so a new email doesn't reset it. Per-order limits are on the free plan; per-customer and per-household limits start on Starter ($19 a month, with a 14-day free trial). <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../limit-per-customer.html">How LimitKit's limits work</a></p>
<p>For the ways to set a product limit, including the free ones, see <a href="limit-quantity-per-customer-shopify.html">how to limit quantity per customer</a> and <a href="one-per-household-limit-shopify.html">how to set a one per household limit</a>.</p>
''',
    faq=[
        ("How does Shopify know a customer has already used a discount code?", "By the email address or phone number they use at checkout. It doesn't compare names or delivery addresses, so a new email with no matching phone number counts as a new customer."),
        ("Why can a customer use my one-per-customer code twice?", "Usually because they used a different email address. The other common cause is a code that was deleted and made again: the new one starts with no history, so past users can use it once more."),
        ("Can I limit an automatic discount to one use per customer?", "Shopify's instructions only show usage limits for discount codes, not automatic discounts. If you need one use each, use a code."),
        ("How do I make a discount code for first-time customers only?", "Set the code's customer eligibility to a segment with number_of_orders = 0. It works for people who already have a customer profile, such as newsletter subscribers. Someone brand new to your store isn't in a segment until they have a profile."),
        ("Can I limit how many items someone buys with a discount code?", "The one use per customer setting doesn't do that. It counts uses of the code, not items. To cap the number of items, set a purchase limit on the product."),
    ],
))


# ---------------------------------------------------------------- 9
s = "limit-free-samples-one-per-customer-shopify"
GUIDES.append(dict(
    slug=s,
    date="2026-12-31",
    title="How to limit free samples to one per customer on Shopify",
    nav="Limit free samples",
    desc="Offer free samples on Shopify without one person emptying the shelf: charge postage, tie the sample to an order or a code, or cap it per order, customer or household.",
    summary="Five ways to offer samples, from free and simple to checked at checkout, and what each one lets through.",
    minutes=5,
    answer="Shopify has no setting that gives each customer one free sample. The free ways to get close are to charge postage on a sample product, give the sample with a purchase through a Buy X get Y discount, or hand out a code that works once per customer. Each has a gap: mostly that a new email address looks like a new customer. To cap samples per customer or per delivery address across orders, the rule has to be checked in Shopify's checkout, which takes an app.",
    body=f'''
<h2>Decide what the limit is first</h2>
<p>"One free sample each" can mean different things, and they need different tools:</p>
<ul>
<li><strong>One of each sample per order.</strong> Nobody can add ten of the same sachet to one cart.</li>
<li><strong>A few samples in total per order.</strong> Any three from the range, not three of everything.</li>
<li><strong>One sample order per person, ever.</strong> The same shopper can't come back next week for more.</li>
<li><strong>One per address.</strong> A new email doesn't earn a second parcel.</li>
</ul>
<p>Write the rule on the sample page in plain words before you build anything. Most shoppers follow a limit they can see.</p>

<h2>Option 1: a sample product, with postage charged</h2>
<p>Make each sample a product with a price of 0 and tracked stock, and leave your normal shipping rates on. A shopper who pays a few dollars for postage is far less likely to order samples they don't want, and the cost of sending them is covered.</p>
<ul>
<li><strong>What it covers:</strong> casual over-ordering. Tracked stock also stops you promising samples you don't have.</li>
<li><strong>What it misses:</strong> the quantity. Nothing here stops ten in one cart, or a second order tomorrow. And if you have a free shipping rate with no minimum, the whole order is free.</li>
</ul>
<p>Shopify's add-to-cart limit can cap how many of each item goes in a cart, but it's one number for the whole store, so a cap of 1 for samples is a cap of 1 for everything else you sell.</p>

<h2>Option 2: a free sample with a purchase</h2>
<p>If samples are meant to go out with orders, Shopify's Buy X get Y discount does it without an app.</p>
<ol>
<li>In <strong>Discounts</strong>, create a <strong>Buy X get Y</strong> discount.</li>
<li>Under what the customer buys, set a minimum quantity or a minimum spend, and choose the products or collections that count.</li>
<li>Under what the customer gets, choose the sample products, a quantity of 1, and <strong>Free</strong>.</li>
<li>Tick the option that sets a maximum number of uses per order and enter 1, so a bigger cart doesn't earn a pile of samples.</li>
</ol>
<ul>
<li><strong>What it covers:</strong> samples only go to paying customers, one per order.</li>
<li><strong>What it misses:</strong> the shopper has to add the sample to the cart themselves; Shopify takes the price off but doesn't add the item. Say so on the cart page or the product page. Give the sample a real price, too: the discount makes one free, and anyone who wants more pays for them.</li>
</ul>

<h2>Option 3: a code that works once</h2>
<p>Give the sample product a real price, then create a discount code for 100% off that product and tick the option that limits it to one use per customer. Send the code by email to people who sign up.</p>
<ul>
<li><strong>What it covers:</strong> one free sample per email address, and you choose who gets the code.</li>
<li><strong>What it misses:</strong> Shopify recognises a customer by email or phone number, so a new email is a new customer. The code counts uses, not items, so put three samples in a cart and try the code before you send it out. See <a href="limit-discount-code-one-per-customer-shopify.html">how to limit a discount code to one use per customer</a> for the gaps and the fixes.</li>
</ul>

<h2>Option 4: check the orders by hand</h2>
<p>For a small store this is a fair answer. Before you pack sample orders, sort them by delivery address and cancel the repeats. Put a line in your sample terms saying one per household and that extra orders will be cancelled. It costs you time on every batch, and the shopper finds out after they've ordered, not before.</p>

<h2>Option 5: a limit checked at checkout</h2>
<p>Apps on the Shopify App Store can add a rule to the cart and checkout that Shopify itself enforces. That's the only kind of limit that also holds for cart links and the express payment buttons, which never load your product page. For samples, look for three things:</p>
<ul>
<li><strong>Counting past orders</strong>, so "one each" means one in total and not one per cart. Counting by customer needs shoppers to log in.</li>
<li><strong>Counting by delivery address</strong>, which works for guests and isn't reset by a new email.</li>
<li><strong>One limit shared across several products</strong>, for "any three samples from the range".</li>
</ul>
<p>Test whichever you choose on a hidden product first. See <a href="test-purchase-limit-shopify.html">how to test a purchase limit before it goes live</a>.</p>

<h2>Doing it with LimitKit</h2>
<p>I built LimitKit for the limited releases at my own whisky store, and the same limits suit samples.</p>
<ul>
<li><strong>One of each sample per order</strong> is a per-order limit, which is on the free plan.</li>
<li><strong>One per customer or one per household, across all their orders,</strong> starts on Starter ($19 a month, with a 14-day free trial). Per-customer limits ask shoppers to log in. Per-household limits go by the delivery address, so they work for guests; orders collected in store have no delivery address and aren't counted by a household limit.</li>
<li><strong>A limit shared across your sample range</strong> (any three in total), or one that resets each month, is on Pro ($39 a month).</li>
</ul>
<p>LimitKit doesn't make a product free or add it to the cart. It only caps how many each order, customer or household can buy, and Shopify checks that in the cart and at checkout. Pair it with a price of 0 or one of the discounts above. <a href="{app(s, "body")}">LimitKit on the Shopify App Store</a> · <a href="../limit-per-customer.html">How LimitKit's limits work</a></p>
<p>Related: <a href="one-per-household-limit-shopify.html">how to set a one per household limit</a> and <a href="limit-quantity-per-customer-shopify.html">how to limit quantity per customer</a>.</p>
''',
    faq=[
        ("Can Shopify limit free samples to one per customer without an app?", "Not directly. You can get close with a discount code that works once per customer, or by giving the sample with a purchase through a Buy X get Y discount limited to one use per order. Neither counts what a person has had across several orders under different email addresses."),
        ("Should I charge shipping on free samples?", "Usually, yes. Postage covers your cost and is the simplest way to put off people who order samples they don't want. If the sample goes out with a paid order, it travels with that order anyway."),
        ("Does a Buy X get Y discount add the free sample to the cart?", "No. The shopper adds the sample themselves and Shopify takes the price off once the cart qualifies. Tell shoppers to add it, on the product page or in the cart."),
        ("How do I stop the same person ordering samples again with a new email?", "Count by delivery address instead of by email. You can do that by hand before packing, or with a per-household limit from a checkout validation app. Someone can still use a different address, so keep a line in your terms that lets you cancel extra orders."),
        ("Can I let shoppers choose any three samples?", "A limit of one on each sample product doesn't do it, because that allows one of every sample. You need one limit shared across the sample products, which comes from an app."),
    ],
))


# ---------------------------------------------------------------- page shell

def head(title, desc, canonical, campaign, ld):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)} · LimitKit</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="../mark.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=IBM+Plex+Sans:wght@400;600&display=swap">
<link rel="stylesheet" href="../style.css?v=20261203">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="announce" role="note"><div class="wrap"><strong>Founding stores: every Pro feature free, for good.</strong> <span>Only the first 20 stores.</span> <a href="{APP}?utm_source=limitkit.com&amp;utm_medium=website&amp;utm_campaign={campaign}-announce">Install to claim it</a></div></div>
<header class="site"><div class="wrap">
  <a class="brand" href="../"><img src="../mark.svg" alt="" width="30" height="30">LimitKit</a>
  <div class="head-right"><nav class="site" aria-label="Main"><a href="../#checkout">Why checkout</a><a href="../#features">Features</a><a href="../#plans">Plans</a><a href="./" aria-current="page">Guides</a><a href="../support.html">Support</a></nav><a class="btn primary small" href="{APP}?utm_source=limitkit.com&amp;utm_medium=website&amp;utm_campaign={campaign}-header">Install free</a></div>
</div></header>
'''


FOOTER = '''
<footer class="site"><div class="wrap">
  <a class="brand" href="../"><img src="../mark.svg" alt="" width="24" height="24">LimitKit</a>
  <nav class="guides" aria-label="Guides"><a href="./">Guides</a><a href="../limit-per-customer.html">Limit per customer</a><a href="../product-drops.html">Product drops</a><a href="../members-early-access.html">Members early access</a></nav>
  <span>© 2026 LimitKit · <a href="../support.html">Support</a> · <a href="../privacy.html">Privacy</a></span>
</div></footer>
</body>
</html>
'''

AUTHOR = {"@type": "Person", "name": "John Jarvis", "url": "https://limitkit.com/"}
PUBLISHER = {"@type": "Organization", "name": "LimitKit", "url": "https://limitkit.com/", "logo": "https://limitkit.com/mark.svg"}

from datetime import date as _d
for g in GUIDES:
    g_date = g.get("date", DATE)
    g_text = _d.fromisoformat(g_date).strftime("%-d %B %Y") if os.name != "nt" else _d.fromisoformat(g_date).strftime("%#d %B %Y")
    url = f"https://limitkit.com/guides/{g['slug']}.html"
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["desc"],
         "author": AUTHOR, "publisher": PUBLISHER, "datePublished": g_date, "dateModified": g_date,
         "mainEntityOfPage": url},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in g["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Guides", "item": "https://limitkit.com/guides/"},
            {"@type": "ListItem", "position": 2, "name": g["title"], "item": url}]},
    ]
    others = [o for o in GUIDES if o is not g]
    related = "\n".join(f'<li><a href="{o["slug"]}.html"><h3>{o["title"]}</h3><p>{o["summary"]}</p></a></li>' for o in others)
    page = head(g["title"], g["desc"], url, f"guide-{g['slug']}", ld) + f'''
<main class="doc"><div class="wrap">
<article class="article">
  <p class="crumbs"><a href="./">&larr; All guides</a></p>
  <h1>{g["title"]}</h1>
  <p class="byline">By John Jarvis · Updated {g_text} · {g["minutes"]} minute read</p>
  <div class="answer"><strong>Short answer</strong><p>{g["answer"]}</p></div>
{g["body"]}
  <h2>Questions</h2>
{faq(g["faq"])}
  <p class="author">Written by John Jarvis. I run a whisky store on Shopify and built LimitKit, a Shopify app for purchase limits and product drops, so I'm not neutral, but I've tried to be fair about the free options. Questions or corrections: <a href="mailto:support@limitkit.com">support@limitkit.com</a></p>
</article>

<section class="related" aria-labelledby="more">
  <h2 id="more">More guides</h2>
  <ul class="guide-list">
{related}
  </ul>
</section>
</div></main>
''' + FOOTER
    with open(os.path.join(OUT, g["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)

# ---------------------------------------------------------------- index
url = "https://limitkit.com/guides/"
title = "Guides to purchase limits and product drops on Shopify"
desc = "Plain-English guides for Shopify stores selling limited releases: purchase limits per customer, stopping resellers, timed launches, members early access and a release-day checklist."
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "description": desc, "url": url,
      "hasPart": [{"@type": "Article", "headline": g["title"], "url": f"https://limitkit.com/guides/{g['slug']}.html"} for g in GUIDES]}
items = "\n".join(f'<li><a href="{g["slug"]}.html"><h3>{g["title"]}</h3><p>{g["summary"]}</p></a></li>' for g in GUIDES)
page = head(title, desc, url, "guides-index", ld) + f'''
<main class="doc"><div class="wrap">
  <h1>Guides</h1>
  <p class="lede">Plain-English guides for Shopify stores selling limited releases. Each one covers the free and built-in options first, and says what they miss.</p>
  <ul class="guide-list">
{items}
  </ul>
  <p class="author">Written by John Jarvis, who runs a whisky store on Shopify and built LimitKit. Something wrong or missing? <a href="mailto:support@limitkit.com">support@limitkit.com</a></p>
</div></main>
''' + FOOTER
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(page)

print("wrote", len(GUIDES) + 1, "pages")
for g in GUIDES:
    print(g["slug"], len(g["title"]), len(g["desc"]))
