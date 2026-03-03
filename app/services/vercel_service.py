import logging
import httpx
from app.config import settings

logger = logging.getLogger(__name__)

class VercelService:
    @staticmethod
    async def deploy_landing_page(project_id: str, project_name: str, lp_data: dict) -> dict:
        """
        Deploy a premium landing page to Vercel with integrated lead capture.
        """
        if not settings.vercel_token:
            logger.error("VERCEL_TOKEN not configured")
            return {"status": "error", "message": "Vercel token missing"}

        headers = {
            "Authorization": f"Bearer {settings.vercel_token}",
            "Content-Type": "application/json"
        }

        html_content = VercelService._generate_html(project_id, lp_data)

        # We use a unique project name based on name + ID to avoid conflicts
        slug = f"{project_name.lower().replace(' ', '-')}-{project_id[:4]}"

        deployment_data = {
            "name": slug,
            "files": [
                {
                    "file": "index.html",
                    "data": html_content
                }
            ],
            "projectSettings": {
                "framework": None
            }
        }

        async with httpx.AsyncClient() as client:
            try:
                url = "https://api.vercel.com/v13/deployments"
                if settings.vercel_team_id:
                    url += f"?teamId={settings.vercel_team_id}"

                response = await client.post(url, headers=headers, json=deployment_data)
                
                if response.status_code != 200:
                    logger.error(f"Vercel deployment failed: {response.text}")
                    return {"status": "error", "message": f"Vercel error: {response.status_code}"}

                data = response.json()
                return {
                    "status": "success",
                    "url": f"https://{data.get('url')}",
                    "deployment_id": data.get("id")
                }

            except Exception as e:
                logger.exception("Exception during Vercel deployment")
                return {"status": "error", "message": str(e)}

    @staticmethod
    def _generate_html(project_id: str, lp_data: dict) -> str:
        """Generate a premium, high-conversion HTML template."""
        hero = lp_data.get("hero_section", {})
        problems = lp_data.get("problem_section", {})
        solution = lp_data.get("solution_section", {})
        features = lp_data.get("feature_list", [])
        pricing = lp_data.get("pricing_section", {})
        cta = lp_data.get("call_to_action", {})

        # Build fearures grid
        features_html = ""
        for f in features:
            features_html += f"""
            <div class="p-8 rounded-2xl bg-white/5 border border-white/10 backdrop-blur-md hover:bg-white/10 transition-all duration-300 group">
                <div class="w-12 h-12 rounded-lg bg-blue-500/20 flex items-center justify-center mb-6 text-blue-400 text-2xl group-hover:scale-110 transition-transform">
                    ✨
                </div>
                <h3 class="text-xl font-bold text-white mb-3">{f.get('title')}</h3>
                <p class="text-gray-400 leading-relaxed">{f.get('description')}</p>
            </div>
            """

        # Build problems list
        problems_html = ""
        for p in problems.get('pain_points', []):
            problems_html += f"""
            <li class="flex items-start space-x-3 text-gray-300">
                <span class="text-red-500 mt-1">✕</span>
                <span>{p}</span>
            </li>
            """

        html = f"""
<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{hero.get('headline', 'Premium Launch')}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        body {{ font-family: 'Outfit', sans-serif; }}
        .glass {{ background: rgba(255, 255, 255, 0.03); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); }}
        .hero-gradient {{ background: radial-gradient(circle at top right, rgba(59, 130, 246, 0.15), transparent), radial-gradient(circle at bottom left, rgba(147, 51, 234, 0.1), transparent); }}
    </style>
</head>
<body class="bg-[#030712] text-gray-100 selection:bg-blue-500/30">
    <div class="fixed inset-0 hero-gradient -z-10"></div>

    <!-- Nav -->
    <nav class="fixed top-0 w-full z-50 glass">
        <div class="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
            <div class="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                LaunchFast
            </div>
            <a href="#join" class="px-6 py-2 rounded-full bg-blue-600 hover:bg-blue-700 text-white font-semibold transition-all">
                Get Early Access
            </a>
        </div>
    </nav>

    <!-- Hero -->
    <header class="pt-40 pb-20 px-6 text-center max-w-5xl mx-auto">
        <div class="inline-block px-4 py-1.5 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-sm font-medium mb-8">
            🚀 The Future of Growth is Here
        </div>
        <h1 class="text-6xl md:text-7xl font-bold tracking-tight text-white mb-8 leading-[1.1]">
            {hero.get('headline', 'Standardise Your Success')}
        </h1>
        <p class="text-xl text-gray-400 mb-12 max-w-2xl mx-auto leading-relaxed">
            {hero.get('subheadline', 'Automate market validation and focus on what matters.')}
        </p>
        <div class="flex flex-col sm:flex-row items-center justify-center gap-4">
            <a href="#join" class="w-full sm:w-auto px-10 py-4 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-lg shadow-lg shadow-blue-500/20 transition-all">
                {hero.get('cta_text', 'Start Scaling Now')}
            </a>
            <a href="#features" class="w-full sm:w-auto px-10 py-4 rounded-xl glass hover:bg-white/5 text-white font-bold text-lg transition-all">
                Learn More
            </a>
        </div>
    </header>

    <!-- Problems -->
    <section class="py-24 px-6 max-w-4xl mx-auto">
        <div class="p-12 rounded-3xl bg-red-500/5 border border-red-500/10">
            <h2 class="text-3xl font-bold mb-10 text-center text-white">{problems.get('title', 'Tired of slow growth?')}</h2>
            <ul class="grid md:grid-cols-2 gap-6">
                {problems_html}
            </ul>
        </div>
    </section>

    <!-- Solution -->
    <section class="py-24 px-6 text-center glass border-y-0">
        <div class="max-w-4xl mx-auto">
            <h2 class="text-4xl md:text-5xl font-bold mb-8 text-white">{solution.get('title', 'Meet your new unfair advantage')}</h2>
            <p class="text-2xl text-blue-400 font-medium mb-4 italic">"{solution.get('value_prop', '')}"</p>
        </div>
    </section>

    <!-- Features -->
    <section id="features" class="py-32 px-6 max-w-7xl mx-auto">
        <div class="grid md:grid-cols-3 gap-8">
            {features_html}
        </div>
    </section>

    <!-- Lead Form -->
    <section id="join" class="py-32 px-6">
        <div class="max-w-xl mx-auto p-12 rounded-3xl glass border border-blue-500/20 shadow-2xl shadow-blue-500/10">
            <div class="text-center mb-10">
                <h2 class="text-3xl font-bold text-white mb-4">{cta.get('headline', 'Secure Your Spot')}</h2>
                <p class="text-gray-400">Join 500+ founders using our platform to scale.</p>
            </div>
            
            <form id="leadForm" class="space-y-4">
                <input type="text" id="name" placeholder="Full Name" required 
                    class="w-full px-5 py-4 rounded-xl bg-white/5 border border-white/10 text-white focus:border-blue-500 focus:outline-none transition-all">
                <input type="email" id="email" placeholder="Work Email" required 
                    class="w-full px-5 py-4 rounded-xl bg-white/5 border border-white/10 text-white focus:border-blue-500 focus:outline-none transition-all">
                <button type="submit" id="submitBtn"
                    class="w-full py-5 rounded-xl bg-gradient-to-r from-blue-600 to-blue-500 text-white font-bold text-xl hover:scale-[1.02] transition-all disabled:opacity-50">
                    {cta.get('button_text', 'Get Early Access')}
                </button>
            </form>
            <div id="msg" class="mt-6 text-center font-medium hidden"></div>
        </div>
    </section>

    <footer class="py-12 px-6 text-center text-gray-500 border-t border-white/5">
        <p>&copy; 2024 LaunchFast AI. All rights reserved.</p>
    </footer>

    <script>
        const form = document.getElementById('leadForm');
        const btn = document.getElementById('submitBtn');
        const msg = document.getElementById('msg');

        form.onsubmit = async (e) => {{
            e.preventDefault();
            btn.disabled = true;
            btn.innerText = 'Sending...';
            
            try {{
                const res = await fetch('{settings.backend_url}/api/v1/lifecycle/{project_id}/capture-lead', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{
                        name: document.getElementById('name').value,
                        email: document.getElementById('email').value,
                        source: 'premium_landing_page'
                    }})
                }});
                
                if(res.ok) {{
                    form.classList.add('hidden');
                    msg.classList.remove('hidden');
                    msg.innerText = '✅ Success! Redirecting you soon...';
                    msg.className = 'mt-6 text-center font-medium text-green-400';
                }} else {{
                    throw new Error('Failed');
                }}
            }} catch (err) {{
                msg.classList.remove('hidden');
                msg.innerText = '❌ Something went wrong. Please try again.';
                msg.className = 'mt-6 text-center font-medium text-red-400';
                btn.disabled = false;
                btn.innerText = '{cta.get('button_text', 'Join Now')}';
            }}
        }};
    </script>
</body>
</html>
        """
        return html
