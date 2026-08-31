from django.core.management.base import BaseCommand
from django.contrib.sites.models import Site
from django.utils import timezone

from core.models import Article, FAQ, Industry, NetworkLocation, Service, SiteSettings, TradeRoute


SERVICES = [
    {
        "slug": "air-freight", "name": "Air Freight", "icon": "✈", "eyebrow": "TIME-CRITICAL LOGISTICS",
        "short_description": "International air cargo for urgent, high-value and schedule-sensitive shipments.",
        "description": "Lightex Cargo coordinates airport-to-airport and door-to-door air freight with routing designed around cargo readiness, required delivery date, shipment dimensions and available airline capacity. We help customers compare priority and standard services, prepare transport documents and coordinate pickup, export handling, transit milestones, import procedures and final delivery where requested.",
        "features": ["Priority and standard air cargo", "Airport-to-airport and door-to-door options", "Consolidated and direct services", "AWB and document coordination", "Time-critical shipment support", "Milestone visibility through My Lightex"],
        "use_cases": ["Electronics and high-value goods", "Urgent spare parts", "Samples and commercial documents", "Seasonal retail cargo", "Production-critical components"],
        "process_steps": ["Share cargo details and ready date", "We compare routing and airline options", "Approve the commercial offer", "Pickup and export handling are coordinated", "Shipment milestones are published", "Import and final delivery are completed as agreed"],
        "seo_title": "International Air Freight Services | Lightex Cargo",
        "seo_description": "Request international air freight for urgent and high-value cargo. Lightex Cargo coordinates routing, pickup, airline transport, customs and delivery.",
        "sort_order": 10,
    },
    {
        "slug": "ocean-freight", "name": "Ocean Freight", "icon": "▤", "eyebrow": "GLOBAL CONTAINER SHIPPING",
        "short_description": "FCL, LCL and project cargo solutions across major international ports.",
        "description": "For high-volume and cost-sensitive cargo, Lightex Cargo arranges ocean freight using full-container, less-than-container and project-cargo options. We coordinate booking, origin pickup, port handling, export documentation, transshipment planning, destination procedures and onward road or rail delivery where required.",
        "features": ["FCL 20ft, 40ft and 40HC planning", "LCL consolidation", "Port-to-port and door-to-door coordination", "Transshipment and multimodal routing", "Oversized and project cargo review", "Bill of lading document support"],
        "use_cases": ["Industrial equipment", "Retail and consumer goods", "Raw materials", "Furniture and building products", "Regular import programs"],
        "process_steps": ["Confirm origin, destination and container requirement", "Select carrier and sailing option", "Book equipment and pickup", "Complete export and port procedures", "Monitor sailing and transshipment milestones", "Coordinate destination clearance and delivery"],
        "seo_title": "Ocean Freight & Container Shipping | Lightex Cargo",
        "seo_description": "FCL and LCL ocean freight, container shipping and multimodal delivery coordinated by Lightex Cargo across major global ports.",
        "sort_order": 20,
    },
    {
        "slug": "road-freight", "name": "Road Freight", "icon": "▣", "eyebrow": "EURASIA ROAD TRANSPORT",
        "short_description": "FTL, LTL and dedicated trucking across Europe, Turkey, the Caucasus and Central Asia.",
        "description": "Lightex Cargo coordinates cross-border road freight for full truckload, part load and dedicated vehicle movements. Route planning considers cargo type, vehicle requirement, border procedures, permits, transit countries and the requested delivery window.",
        "features": ["FTL and LTL transport", "Curtainsider, box and specialized vehicle planning", "Door-to-door delivery", "Cross-border documentation coordination", "Regular and express trucking", "Status updates during transit"],
        "use_cases": ["European imports and exports", "Turkey–Caucasus trade", "Machinery and spare parts", "Palletized commercial cargo", "Flexible door-to-door shipments"],
        "process_steps": ["Confirm cargo and addresses", "Select vehicle and route", "Schedule loading", "Coordinate export and transit documents", "Track border and transit milestones", "Complete final delivery"],
        "seo_title": "International Road Freight, FTL & LTL | Lightex Cargo",
        "seo_description": "International FTL, LTL and dedicated road freight across Europe, Turkey, the Caucasus and Central Asia with door-to-door coordination.",
        "sort_order": 30,
    },
    {
        "slug": "rail-freight", "name": "Rail Freight", "icon": "▥", "eyebrow": "EURASIAN RAIL CORRIDORS",
        "short_description": "Rail options connecting China, Central Asia, the Caucasus and Europe.",
        "description": "Rail freight can provide a useful balance between transit time and cost on supported Eurasian corridors. Lightex Cargo evaluates terminal availability, container type, departure frequency, border changes, multimodal legs and final-mile requirements before proposing a route.",
        "features": ["China–Caucasus rail planning", "China–Europe routing support", "Containerized rail freight", "Rail + road multimodal delivery", "Terminal coordination", "Cross-border milestone tracking"],
        "use_cases": ["Regular China imports", "Industrial components", "Consumer goods", "Cargo requiring faster transit than conventional ocean routing", "Containerized Eurasian trade"],
        "process_steps": ["Review cargo and corridor", "Confirm terminal and schedule availability", "Arrange origin transport", "Load and dispatch rail container", "Monitor border and terminal milestones", "Coordinate final-mile delivery"],
        "seo_title": "China–Europe & Eurasia Rail Freight | Lightex Cargo",
        "seo_description": "Rail freight planning across China, Central Asia, the Caucasus and Europe with container, terminal and final-mile coordination.",
        "sort_order": 40,
    },
    {
        "slug": "customs-clearance", "name": "Customs Coordination", "icon": "✓", "eyebrow": "BORDER & DOCUMENT SUPPORT",
        "short_description": "Documentation and customs coordination integrated with international freight movements.",
        "description": "International transport works best when commercial documents, commodity information and border requirements are checked before cargo moves. Lightex Cargo coordinates with customs brokers and relevant service providers to help customers prepare transport and clearance workflows alongside the freight plan.",
        "features": ["Commercial document review", "HS-code information handoff", "Import and export workflow coordination", "Broker communication", "Transit-document support", "Shipment and clearance milestone alignment"],
        "use_cases": ["New importers", "Multi-country routes", "Time-sensitive shipments", "Machinery and industrial goods", "Regular commercial imports"],
        "process_steps": ["Collect commercial documents", "Review transport and customs data", "Identify missing information", "Coordinate with appointed broker", "Align release with carrier milestones", "Arrange onward delivery"],
        "seo_title": "Customs Clearance Coordination | Lightex Cargo",
        "seo_description": "Coordinate customs documentation and broker workflows alongside international freight with Lightex Cargo.",
        "sort_order": 50,
    },
    {
        "slug": "warehousing", "name": "Warehousing & Fulfilment", "icon": "⌂", "eyebrow": "STORAGE & DISTRIBUTION",
        "short_description": "Warehousing, cross-docking and distribution support connected to your freight flow.",
        "description": "Lightex Cargo can coordinate storage, consolidation, cross-docking and distribution requirements as part of an international logistics plan. The solution is designed around location, pallet or cubic-meter requirement, handling needs, inventory duration and delivery pattern.",
        "features": ["Short- and medium-term storage", "Cross-docking", "Consolidation and deconsolidation", "Pallet handling", "Order preparation through selected partners", "Freight-to-warehouse coordination"],
        "use_cases": ["Import buffers", "E-commerce inventory", "Project staging", "Regional distribution", "Consolidation before export"],
        "process_steps": ["Define storage and handling requirement", "Select suitable facility", "Plan inbound transport", "Receive and record cargo", "Handle agreed warehouse operations", "Dispatch to final destination"],
        "seo_title": "Warehousing & Fulfilment Logistics | Lightex Cargo",
        "seo_description": "Warehousing, cross-docking, consolidation and distribution support integrated with international freight forwarding.",
        "sort_order": 60,
    },
]

ROUTES = [
    ("china-azerbaijan", "China to Azerbaijan", "China", "China", "Azerbaijan", "Azerbaijan", "Move commercial cargo from Chinese manufacturing hubs to Azerbaijan using air, rail, road or multimodal options selected around speed, volume and budget.", "3–7 days", "15–25 days", "18–28 days", "30–45 days"),
    ("china-georgia", "China to Georgia", "China", "China", "Georgia", "Georgia", "Freight solutions from China to Georgia with air, rail, road and sea-linked multimodal routing through regional gateways.", "3–7 days", "15–25 days", "18–30 days", "30–45 days"),
    ("china-turkey", "China to Turkey", "China", "China", "Turkey", "Turkey", "Air, rail and ocean freight planning between major Chinese origins and Turkish commercial centers and ports.", "3–7 days", "16–28 days", "20–32 days", "28–42 days"),
    ("china-europe", "China to Europe", "China", "China", "Europe", "Europe", "Compare air, rail and ocean options for China–Europe supply chains, including door delivery and multimodal connections.", "3–8 days", "14–24 days", "18–35 days", "28–45 days"),
    ("europe-azerbaijan", "Europe to Azerbaijan", "Europe", "Europe", "Azerbaijan", "Azerbaijan", "Road, air and multimodal freight from European suppliers to Azerbaijan with pickup and cross-border coordination.", "2–6 days", "Ask for schedule", "7–16 days", "20–35 days"),
    ("netherlands-azerbaijan", "Netherlands to Azerbaijan", "Netherlands", "Netherlands", "Azerbaijan", "Azerbaijan", "Freight from the Netherlands to Azerbaijan by road, air or ocean-linked multimodal service for commercial cargo.", "2–5 days", "Ask for schedule", "8–16 days", "22–38 days"),
    ("germany-azerbaijan", "Germany to Azerbaijan", "Germany", "Germany", "Azerbaijan", "Azerbaijan", "Door-to-door road and air freight planning from German industrial and commercial origins to Azerbaijan.", "2–5 days", "Ask for schedule", "7–15 days", "22–38 days"),
    ("turkey-azerbaijan", "Turkey to Azerbaijan", "Turkey", "Turkey", "Azerbaijan", "Azerbaijan", "Regular road and air cargo options between Turkey and Azerbaijan for palletized, industrial and retail goods.", "1–4 days", "Ask for schedule", "3–8 days", "Ask for schedule"),
    ("azerbaijan-europe", "Azerbaijan to Europe", "Azerbaijan", "Azerbaijan", "Europe", "Europe", "Export freight from Azerbaijan to European destinations using road, air and multimodal corridors.", "2–6 days", "Ask for schedule", "7–16 days", "22–40 days"),
    ("europe-georgia", "Europe to Georgia", "Europe", "Europe", "Georgia", "Georgia", "Road, air and sea-linked transport for European cargo moving to Georgia and the wider Caucasus.", "2–6 days", "Ask for schedule", "6–14 days", "18–32 days"),
    ("turkey-central-asia", "Turkey to Central Asia", "Turkey", "Turkey", "Central Asia", "Central Asia", "Road and multimodal planning from Turkey to Kazakhstan, Uzbekistan and neighboring Central Asian markets.", "3–8 days", "10–20 days", "8–18 days", "Ask for route"),
    ("europe-central-asia", "Europe to Central Asia", "Europe", "Europe", "Central Asia", "Central Asia", "Cross-border road and multimodal freight connecting European suppliers with Central Asian destinations.", "3–8 days", "10–22 days", "10–22 days", "Ask for route"),
]

INDUSTRIES = [
    ("automotive", "Automotive", "◈", "Inbound components, spare parts and production-critical freight for automotive supply chains.", ["Time-critical spare parts", "Supplier pickup coordination", "Pallet and crate handling", "Air, road and multimodal options", "Production-schedule visibility"]),
    ("electronics", "Electronics & Technology", "◇", "Secure routing for high-value electronics, components and technology products.", ["High-value shipment planning", "Air freight and express routing", "Serialised cargo handling requirements", "Secure handoffs", "Delivery milestone visibility"]),
    ("industrial", "Industrial & Machinery", "⚙", "Freight planning for machinery, production equipment, tools and industrial components.", ["Oversized cargo review", "Crating and loading coordination", "Project cargo planning", "Road, ocean and multimodal transport", "Site-delivery coordination"]),
    ("retail", "Retail & Consumer Goods", "▦", "Scalable import and distribution support for seasonal and ongoing retail flows.", ["FCL and LCL imports", "Air replenishment", "Consolidation", "Warehousing support", "Multi-destination delivery planning"]),
    ("food", "Food & Perishables", "◉", "Transport planning for suitable food products with time, handling and temperature requirements considered before booking.", ["Time-sensitive route planning", "Temperature requirement review", "Document coordination", "Air and refrigerated-road options where available", "Delivery-window planning"]),
    ("energy", "Energy & Projects", "⌁", "Project and industrial logistics for equipment, components and complex delivery requirements.", ["Heavy and out-of-gauge review", "Route surveys through selected partners", "Project staging", "Multimodal coordination", "Milestone reporting"]),
    ("ecommerce", "E-commerce", "◎", "International inbound freight, storage and distribution workflows for growing online retailers.", ["Supplier consolidation", "Air and ocean import options", "Inventory receiving", "Fulfilment partner coordination", "Returns-flow planning"]),
    ("pharma", "Healthcare & Pharma", "✚", "Careful logistics planning for eligible healthcare cargo with documentation and handling requirements reviewed before acceptance.", ["Time-sensitive transport", "Temperature requirement review", "Document checks", "Controlled handoff planning", "Shipment visibility"]),
]

FAQS = [
    ("Quotes", "What information do I need for a freight quote?", "At minimum, provide the origin, destination, cargo description, number of pieces, gross weight, volume or dimensions, ready date and preferred transport mode. Incoterm, HS code and pickup or delivery addresses help us prepare a more accurate proposal."),
    ("Quotes", "How quickly will I receive a quotation?", "Response time depends on the route and cargo. Straightforward requests can often be reviewed quickly, while project cargo, dangerous goods, special equipment and uncommon routes may require carrier confirmation. The website records your request immediately and gives you a reference number."),
    ("Tracking", "What can I use to track a shipment?", "Public tracking accepts a Lightex tracking number and, when enabled for that shipment, a registered external reference such as an AWB or bill-of-lading reference. Some carrier milestones can be published only after they are confirmed."),
    ("Tracking", "Why is my shipment not found?", "The reference may be incorrect, the shipment may not yet have been published to the tracking portal, or public tracking may be disabled for that record. Check the reference and contact support if the shipment was booked recently."),
    ("Air Freight", "When should I use air freight?", "Air freight is normally considered when transit time, cargo value, production urgency or stock availability is more important than the lowest transport cost. Chargeable weight, dimensions, commodity and route determine the commercial result."),
    ("Ocean Freight", "What is the difference between FCL and LCL?", "FCL reserves a full container for one shipment, while LCL combines compatible cargo from multiple shippers in a shared container. The better option depends on volume, handling, timing, origin, destination and total landed logistics cost."),
    ("Road Freight", "What is FTL and LTL?", "FTL means full truckload and generally dedicates the vehicle or loading space to one shipment. LTL or part load combines cargo from multiple customers. LTL can reduce cost for smaller shipments but usually involves more handling and schedule dependencies."),
    ("Rail Freight", "Is rail freight faster than sea freight from China?", "On some Eurasian corridors, rail can offer shorter planning transit than conventional ocean routes, but schedules, terminal capacity, border transfers and final-mile legs vary. We compare available options for the specific origin and destination rather than relying on one fixed transit time."),
    ("Customs", "Can Lightex Cargo help with customs clearance?", "Lightex Cargo can coordinate customs workflows and documentation with appointed customs brokers and relevant service providers. The importer or exporter remains responsible for supplying accurate commercial, product and regulatory information."),
    ("Customs", "Do I need an HS code before shipping?", "A correct HS classification is important for customs treatment, duties, restrictions and documentation. If the code is not confirmed, provide a detailed product description and technical information to the responsible customs professional before final declaration."),
    ("Incoterms", "Why does the Incoterm matter?", "The Incoterm helps define which party arranges and pays for transport stages, and where certain risks transfer between seller and buyer. It does not replace the sales contract, customs rules or insurance terms, so the exact commercial agreement should be checked before shipping."),
    ("Cargo", "Can I ship dangerous goods?", "Some dangerous goods can be transported when correctly classified, packed, documented and accepted by the selected carrier. Always declare dangerous goods at the quotation stage. Carrier, route and mode restrictions can apply."),
    ("Cargo", "How is air-freight chargeable weight calculated?", "Air freight commonly uses the higher of actual gross weight and volumetric weight. The volumetric divisor can vary by service and carrier, so the quotation should confirm the applied calculation rather than assuming one universal number."),
    ("Documents", "Which documents are normally needed for international freight?", "Common commercial shipments may require a commercial invoice, packing list and transport document, with additional certificates, permits, origin documents or product-specific paperwork depending on the commodity and countries involved."),
    ("Accounts", "What is My Lightex?", "My Lightex is the customer area for shipments and quotation requests linked to your account. It can show shipment milestones, quote status and customer-visible documents when those records are assigned to your user."),
    ("Security", "Are shipment documents public?", "No. Customer documents are served through authenticated account pages and access is checked against the user linked to the shipment. Public tracking is separate and does not expose private uploaded documents."),
]

ARTICLES = [
    {
        "slug": "air-vs-sea-vs-rail-vs-road-freight", "title": "Air vs Sea vs Rail vs Road Freight: How to Choose", "category": "Freight Planning", "reading_minutes": 9,
        "excerpt": "A practical framework for choosing an international freight mode based on time, cost, cargo profile, handling risk and route availability.",
        "body": """Choosing a freight mode is not simply a contest between the cheapest and fastest option. A useful decision starts with the commercial requirement: when must the cargo arrive, what happens if it is late, how much space does it occupy, how sensitive is it to handling, and which corridors are realistically available from the origin to the final destination?\n\nAir freight is normally the first option considered for urgent, high-value or production-critical cargo. Its main advantage is speed, but the price is strongly influenced by chargeable weight, dimensions and route capacity. Large lightweight packages can cost more than expected because volumetric weight may exceed actual gross weight. Airport handling, pickup, customs and final delivery should also be included when comparing door-to-door cost.\n\nOcean freight is often the natural choice for large volumes, regular container flows and cargo where transit time is less critical. Full-container load can reduce handling because the shipper controls the container load, while LCL can make sense for smaller volumes that do not justify a full container. The trade-off is a longer transit chain involving consolidation, port cutoffs, sailing schedules, possible transshipment and destination handling.\n\nRail freight can be valuable on supported Eurasian corridors when a business needs something between air and ocean in both time and cost. The practical result depends on terminal access, departure frequency, border transfers, container availability and the road legs before and after the train. It should therefore be compared route by route instead of treated as a universal fixed-time service.\n\nRoad freight is highly flexible for regional and continental movements. It can provide direct pickup and delivery with fewer terminal handoffs than some other modes. Full-truckload is suitable when volume, security or scheduling justifies a dedicated vehicle. Part-load services can reduce cost for smaller shipments but may include consolidation and additional handling. Border procedures, transit permits and driver or equipment availability influence the final schedule.\n\nMultimodal transport combines these strengths. A China–Caucasus shipment, for example, may use rail for the long-haul corridor and road for final delivery, while an ocean container may continue inland by rail or truck. The best plan is the one that meets the customer's actual delivery requirement with acceptable cost, risk and operational complexity.\n\nBefore requesting a quote, prepare the cargo description, dimensions, gross weight, number of pieces, origin and destination addresses, ready date and Incoterm. If the cargo is dangerous, temperature-sensitive, oversized or high value, state that immediately. These details allow a freight forwarder to compare realistic options rather than provide a misleading headline rate.\n\nLightex Cargo's quotation flow is designed around this comparison. Customers can submit the same core shipment data once, indicate a preferred mode or select multimodal/unsure, and let the commercial team review suitable routing. Transit ranges shown on route pages are planning indicators only; carrier schedules and border conditions must be confirmed for the actual shipment.""",
        "seo_title": "Air vs Sea vs Rail vs Road Freight: Choosing the Right Mode",
        "seo_description": "Compare air, ocean, rail and road freight by speed, cost, cargo profile, handling and route availability before choosing an international transport mode.",
    },
    {
        "slug": "china-to-azerbaijan-freight-guide", "title": "China to Azerbaijan Freight: Planning Air, Rail, Road and Multimodal Cargo", "category": "Trade Lanes", "reading_minutes": 10,
        "excerpt": "What importers should prepare before comparing freight options from China to Azerbaijan.",
        "body": """China to Azerbaijan logistics can use several transport patterns, and the best one depends on the supplier location, cargo size, required arrival date and commercial terms. A useful comparison begins before the cargo leaves the factory. Confirm the exact pickup city, package dimensions, gross weight, commodity, ready date and Incoterm with the supplier.\n\nAir freight is generally used for urgent stock, samples, electronics, spare parts and smaller high-value shipments. Chinese origin airports can differ substantially in capacity and routing, so the nearest airport is not always the best commercial option. The quotation should identify whether pickup, export handling, terminal charges and final delivery in Azerbaijan are included.\n\nRail and rail-road multimodal options can provide a middle ground for suitable containerized cargo. The physical route may include several terminals and border transitions, so schedule reliability is influenced by departure frequency, terminal congestion and interchange timing. Importers should compare the complete origin-to-destination plan instead of only the nominal train transit.\n\nRoad solutions can be relevant for certain cargo profiles and pickup regions, particularly when door-to-door flexibility matters. Long-distance trucking depends on transit-country procedures, vehicle availability and border flow. For smaller shipments, consolidated road services may be cheaper but involve more handling and a less direct schedule than a dedicated vehicle.\n\nOcean-linked multimodal transport can be attractive for larger volumes. A container may move from China by sea to a regional port and continue toward Azerbaijan by feeder, rail or road depending on the chosen corridor. Container type, free-time conditions, port charges and final inland delivery all matter when comparing total landed logistics cost.\n\nCommercial documentation should be prepared consistently. Product descriptions on the invoice and packing list should be specific enough for customs work, quantities and values should agree, and the responsible customs professional should review HS classification and any product-specific permits or certificates. The freight forwarder can coordinate transport information, but the importer remains responsible for accurate commercial and regulatory data.\n\nA strong quotation request includes pickup location, destination, number of packages, weight, dimensions or volume, cargo description, HS code if confirmed, Incoterm, ready date, and whether the goods are dangerous or temperature-controlled. Providing these details early reduces repeated questions and makes different transport offers easier to compare.\n\nLightex Cargo's China–Azerbaijan route page presents indicative modal ranges while the quote workflow captures the details required for a shipment-specific proposal. Because schedules and border conditions change, actual transit and carrier availability should always be confirmed at booking.""",
        "seo_title": "China to Azerbaijan Freight Guide | Air, Rail, Road & Multimodal",
        "seo_description": "Plan China to Azerbaijan freight with air, rail, road and multimodal options. Learn what cargo details, documents and commercial terms to prepare.",
    },
    {
        "slug": "fcl-vs-lcl-container-shipping", "title": "FCL vs LCL: Which Container Shipping Option Fits Your Cargo?", "category": "Ocean Freight", "reading_minutes": 7,
        "excerpt": "Understand full-container and less-than-container shipping before comparing ocean freight quotations.",
        "body": """FCL and LCL solve different shipping problems. Full-container load, or FCL, means the shipper books a complete container. Less-than-container load, or LCL, means cargo is consolidated with compatible shipments from other customers. Neither is automatically cheaper in every case because the total result depends on volume, route, handling and local charges.\n\nFCL becomes attractive as cargo volume grows or when the shipper values reduced handling. The container can normally be packed at the origin facility or designated warehouse, sealed and moved through the port system as one unit. This can be useful for fragile goods, regular imports and cargo that occupies a significant portion of a container.\n\nLCL gives smaller shippers access to ocean freight without paying for an entire container. The cargo is delivered to a consolidation warehouse, combined into a container, moved by sea and deconsolidated near the destination. This introduces additional handling stages and warehouse cutoffs, which should be considered for fragile or extremely time-sensitive goods.\n\nThe comparison should include more than the ocean linehaul. Origin pickup, consolidation or container loading, documentation, terminal handling, destination charges, customs-related handling, deconsolidation and final delivery can change the economic break-even point. A cheap freight line can become an expensive door-to-door shipment when local charges are ignored.\n\nCargo dimensions matter. LCL is often priced using chargeable volume and minimums, while FCL depends on container type and route pricing. Dense heavy cargo may also face operational limits before the container is physically full. The packing plan therefore matters as much as cubic volume.\n\nWhen requesting a quote, send the number of packages, dimensions, gross weight, cargo type, pickup address, destination address, Incoterm and ready date. If you are unsure whether FCL or LCL is more suitable, ask for both where commercially sensible. A forwarder can then compare the complete route rather than making the decision from volume alone.""",
        "seo_title": "FCL vs LCL Container Shipping Explained | Lightex Cargo",
        "seo_description": "Compare FCL and LCL ocean freight by volume, handling, timing and total door-to-door cost to choose the right container shipping option.",
    },
    {
        "slug": "international-freight-documents-checklist", "title": "International Freight Documents: A Practical Shipping Checklist", "category": "Documentation", "reading_minutes": 8,
        "excerpt": "A practical overview of the commercial and transport information commonly prepared for international cargo.",
        "body": """International freight moves more smoothly when commercial and transport information is prepared before booking. Exact requirements depend on the product, countries, transport mode and customs rules, but a consistent document workflow reduces delays and repeated corrections.\n\nThe commercial invoice is one of the central documents. It normally identifies seller and buyer, invoice number and date, product descriptions, quantities, unit and total values, currency, Incoterm and other commercial information. Descriptions should be specific and consistent with the actual goods rather than generic labels that make customs classification difficult.\n\nThe packing list explains how the shipment is physically packed. It commonly includes package count, package type, marks or references, net and gross weights, dimensions and contents by package. The totals should agree with booking data and other commercial documents.\n\nThe main transport document depends on mode. Air shipments use an air waybill, ocean shipments use a bill of lading or sea waybill, and international road transport may use a CMR consignment note. Rail movements have their own transport documentation. These documents describe the transport contract and shipment references but do not replace the commercial invoice.\n\nSome products require certificates, permits, declarations, safety data or origin documentation. Dangerous goods have strict classification, packaging, marking and declaration rules. Food, healthcare products, chemicals, animals, plants, electronics with certain radio functions and other regulated categories may require additional approvals. The responsible customs and regulatory professionals should review requirements before dispatch.\n\nThe HS code affects customs classification, duty treatment and restrictions. A freight forwarder can transmit the classification supplied by the customer or broker, but the importer or exporter should ensure that the code has been determined correctly for the jurisdiction involved.\n\nGood document control also means version control. If an invoice is revised, the packing list, booking instructions and customs data may need to be checked again. File names should be clear, and final approved versions should be distinguishable from drafts. My Lightex includes a private document area for customer-visible shipment files when administrators upload and publish them to the linked account.\n\nBefore cargo pickup, confirm that package counts, weight, dimensions, commodity description, addresses and reference numbers match the latest documents. This small verification can prevent larger problems once cargo has entered a terminal or crossed a border.""",
        "seo_title": "International Freight Documents Checklist | Lightex Cargo",
        "seo_description": "Review commercial invoice, packing list, AWB, bill of lading, CMR, HS-code and other information commonly needed for international freight.",
    },
    {
        "slug": "incoterms-and-freight-quotations", "title": "Why Incoterms Matter When Comparing Freight Quotations", "category": "Commercial Terms", "reading_minutes": 7,
        "excerpt": "A freight price only makes sense when you know which transport stages are included and where responsibility changes.",
        "body": """Two freight quotations can show very different prices while describing different scopes of service. Incoterms are one of the first clues for understanding who is expected to arrange particular transport stages and where certain risks transfer between seller and buyer.\n\nFor example, an EXW transaction can place a much larger transport responsibility on the buyer than a term where the seller delivers the cargo to a named export point. FOB is commonly associated with sea or inland waterway shipments and should not be treated as a universal label for every transport mode. FCA is often more appropriate when cargo is handed to a carrier at an agreed place.\n\nTerms such as CPT, CIP, DAP and DDP describe different arrangements for carriage, insurance or import responsibilities. The exact named place is essential. Writing only DAP without the destination can leave a commercial gap because the scope changes depending on where delivery is defined.\n\nIncoterms do not determine product ownership, payment timing, every customs obligation or the complete sales contract. They also do not automatically tell you which local charges a forwarder's quotation includes. A commercial offer should state its own scope, exclusions and validity clearly.\n\nWhen asking for freight rates, include the agreed Incoterm and named place. If the seller quoted EXW, provide the factory pickup address. If the cargo is delivered to a port or terminal, identify that location. If you are unsure what the sales agreement means operationally, clarify it before booking so pickup, export formalities and local charges are assigned correctly.\n\nLightex Cargo's quote form includes an Incoterm field but does not force customers to select one when it is genuinely unknown. The commercial team can still review the request, but a final door-to-door comparison is more reliable once the responsibility split has been confirmed.""",
        "seo_title": "Incoterms and Freight Quotes: Why the Named Term Matters",
        "seo_description": "Understand how Incoterms affect freight quotation scope, pickup, delivery and responsibility before comparing international logistics offers.",
    },
    {
        "slug": "air-freight-volumetric-weight", "title": "Air Freight Volumetric Weight: What Importers Should Know", "category": "Air Freight", "reading_minutes": 6,
        "excerpt": "Why a lightweight but bulky shipment can be charged at a higher weight than the scale shows.",
        "body": """Aircraft capacity is limited by both weight and space. For this reason, air freight pricing commonly compares actual gross weight with a calculated volumetric or dimensional weight and uses the higher result as the chargeable weight.\n\nA shipment can therefore weigh 80 kilograms on a scale but be charged at a much higher figure if its cartons occupy a large amount of aircraft space. The calculation usually starts with package dimensions, but the divisor and rounding method can vary by carrier, service and market. A quotation should confirm the commercial basis instead of assuming one universal formula.\n\nAccurate dimensions are important. Measure the maximum outside length, width and height of each packed piece, including pallets and protrusions. If package sizes differ, provide them by line rather than using one average carton that does not represent the actual shipment.\n\nPackaging design can materially affect freight cost. Oversized cartons with empty space increase volumetric weight, while better packing density may reduce chargeable weight without changing the product quantity. Packaging changes must still protect the cargo and comply with carrier requirements.\n\nWhen comparing air with road, rail or ocean freight, use final packed dimensions and gross weight for every option. A mode that looks expensive per kilogram may still make sense for small dense cargo when inventory urgency or production downtime is considered.\n\nThe Lightex Cargo quote form accepts both gross weight and cubic volume and also allows package dimensions. Supplying all available measurements helps the commercial team identify inconsistencies before requesting carrier rates.""",
        "seo_title": "Air Freight Volumetric Weight Explained | Lightex Cargo",
        "seo_description": "Learn why air cargo uses chargeable and volumetric weight, why package dimensions matter, and what to provide when requesting an air freight quote.",
    },
    {
        "slug": "how-to-compare-freight-quotes", "title": "How to Compare Freight Quotes Without Missing Hidden Scope Differences", "category": "Freight Planning", "reading_minutes": 8,
        "excerpt": "Compare international logistics offers by scope, transit assumptions, local charges, free time and operational responsibility—not headline price alone.",
        "body": """The lowest number on a freight quotation is not always the lowest logistics cost. International transport offers can differ in pickup scope, terminal handling, customs-related services, destination charges, free time, insurance, delivery and even the point where the quoted transit begins and ends.\n\nStart by normalizing the route. Confirm the exact pickup and delivery locations and whether the offer is door-to-door, port-to-port, airport-to-airport or another combination. A port rate cannot be compared directly with a delivered rate until the missing inland and local charges are added.\n\nNext, compare cargo assumptions. Check chargeable weight, cubic volume, number of pallets or containers, container type and whether the offer assumes stackable cargo. A quotation based on incorrect dimensions can change after booking or terminal measurement.\n\nTransit time needs a definition. Some offers show the main carriage only, while others estimate total door-to-door time. Cutoff dates, departure frequency, transshipment and border procedures can have more effect on arrival than the nominal voyage or flight time.\n\nReview validity and capacity conditions. Freight markets can change quickly, and a rate may be valid only for a short booking window or specific sailing. Check whether equipment or space is subject to confirmation.\n\nFor ocean freight, understand demurrage, detention and free-time conditions. For road freight, check loading and waiting-time assumptions. For air freight, confirm security, terminal and chargeable-weight bases. Dangerous goods, temperature control, oversized cargo and special handling should be declared before the rate is accepted.\n\nFinally, compare communication and operational ownership. A forwarder that clearly states milestones, document requirements and escalation contacts can reduce disruption cost even when the headline freight is not the absolute lowest. A good comparison therefore considers commercial price, scope, service risk and the internal time your team must spend managing the shipment.""",
        "seo_title": "How to Compare International Freight Quotes | Lightex Cargo",
        "seo_description": "Compare freight quotes by route scope, transit assumptions, local charges, free time, cargo basis and operational responsibility instead of headline price alone.",
    },
    {
        "slug": "dangerous-goods-freight-quotation-basics", "title": "Dangerous Goods Freight: What to Declare Before Requesting a Quote", "category": "Cargo Requirements", "reading_minutes": 7,
        "excerpt": "Dangerous goods must be identified before booking so carrier acceptance, packaging and route restrictions can be reviewed correctly.",
        "body": """Dangerous goods cannot be treated as ordinary general cargo during the quotation stage. Classification affects whether a carrier can accept the shipment, which route is available, how the goods must be packed and marked, and which documentation or trained parties are required.\n\nThe first rule is disclosure. Tell the freight provider that the cargo is dangerous goods before a commercial offer is finalized. Provide the UN number, proper shipping name, hazard class, packing group where applicable, quantity, package type and relevant safety data. Batteries, chemicals, aerosols, paints and many other products can fall under regulated transport rules even when they appear familiar in everyday use.\n\nDifferent transport modes apply different detailed regulations and carrier policies. A shipment accepted on one airline or sea service may be restricted on another. Road and rail rules also depend on the countries and regulatory frameworks involved. Route selection must therefore happen after classification, not before.\n\nPackaging is part of compliance. Approved package types, inner packaging, quantity limits, labels, marks and documentation can all matter. Repacking cargo after it reaches a terminal is expensive and can cause significant delay, so requirements should be reviewed before pickup.\n\nDo not guess a classification from a commercial product name. The manufacturer or qualified dangerous-goods professional should supply the necessary product information and documentation. The transport quotation can then be based on the actual regulatory profile.\n\nLightex Cargo's quote form includes a dangerous-goods declaration field so these requests are separated from routine general cargo at the beginning of the workflow. Acceptance remains subject to complete documentation, the chosen mode, carrier approval and applicable regulations.""",
        "seo_title": "Dangerous Goods Freight Quote Basics | Lightex Cargo",
        "seo_description": "Learn what dangerous-goods information to declare before requesting international freight, including classification, UN number, packaging and carrier acceptance.",
    },
]


class Command(BaseCommand):
    help = "Create or update the initial Lightex Cargo website content. Safe to run more than once."

    def handle(self, *args, **options):
        SiteSettings.objects.get_or_create(pk=1, defaults={"site_name": "Lightex Cargo"})
        Site.objects.update_or_create(pk=1, defaults={"domain": "lightexcargo.com", "name": "Lightex Cargo"})

        for item in SERVICES:
            slug = item["slug"]
            Service.objects.update_or_create(slug=slug, defaults=item)

        for index, row in enumerate(ROUTES, start=1):
            slug, name, origin, origin_country, destination, destination_country, summary, air, rail, road, ocean = row
            TradeRoute.objects.update_or_create(slug=slug, defaults={
                "name": name, "origin": origin, "origin_country": origin_country,
                "destination": destination, "destination_country": destination_country,
                "summary": summary, "air_transit": air, "rail_transit": rail,
                "road_transit": road, "ocean_transit": ocean,
                "highlights": ["Door-to-door planning", "Multiple transport modes", "Customs coordination", "Shipment milestone visibility"],
                "is_featured": index <= 6, "sort_order": index * 10,
                "seo_title": f"{origin} to {destination} Freight & Logistics | Lightex Cargo",
                "seo_description": f"Plan {origin} to {destination} freight by available air, road, rail, ocean or multimodal routes with Lightex Cargo.",
            })

        for index, (slug, name, icon, short, capabilities) in enumerate(INDUSTRIES, start=1):
            Industry.objects.update_or_create(slug=slug, defaults={
                "name": name, "icon": icon, "short_description": short,
                "description": f"Lightex Cargo plans international logistics for {name.lower()} cargo by matching transport mode, route, handling requirements and delivery timing to the commercial objective. Requirements are reviewed before booking so the proposed service reflects the actual commodity and operating conditions.",
                "capabilities": capabilities,
                "compliance_notes": ["Cargo acceptance is subject to carrier and route requirements.", "Product-specific regulatory and customs information must be confirmed before dispatch."],
                "sort_order": index * 10,
                "seo_title": f"{name} Logistics & Freight Solutions | Lightex Cargo",
                "seo_description": f"International {name.lower()} logistics and freight planning with air, ocean, road, rail and multimodal transport options from Lightex Cargo.",
            })

        for index, (category, question, answer) in enumerate(FAQS, start=1):
            FAQ.objects.update_or_create(question=question, defaults={"category": category, "answer": answer, "sort_order": index * 10, "is_featured": index <= 8})

        locations = [
            ("Baku", "Azerbaijan", "operations", "Primary operating base and customer coordination."),
            ("Tbilisi", "Georgia", "coverage", "Caucasus service coverage through selected operating partners."),
            ("Istanbul", "Turkey", "coverage", "Turkey and regional corridor coverage through selected operating partners."),
            ("Shanghai", "China", "coverage", "China-origin supplier pickup and freight coordination through selected partners."),
            ("Rotterdam", "Netherlands", "coverage", "European ocean and road freight coverage through selected partners."),
            ("Frankfurt", "Germany", "coverage", "European air and road freight coverage through selected partners."),
            ("Almaty", "Kazakhstan", "coverage", "Central Asia service coverage through selected operating partners."),
        ]
        for i, (city, country, kind, notes) in enumerate(locations, start=1):
            NetworkLocation.objects.update_or_create(city=city, country=country, defaults={"kind": kind, "notes": notes, "sort_order": i * 10})

        now = timezone.now()
        for index, item in enumerate(ARTICLES, start=1):
            defaults = dict(item)
            slug = defaults.pop("slug")
            defaults.setdefault("published_at", now)
            defaults.setdefault("is_published", True)
            defaults.setdefault("is_featured", index <= 3)
            Article.objects.update_or_create(slug=slug, defaults=defaults)

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete: {Service.objects.count()} services, {TradeRoute.objects.count()} routes, "
            f"{Industry.objects.count()} industries, {FAQ.objects.count()} FAQs, {Article.objects.count()} resources."
        ))
