/** @type {import('tailwindcss').Config} */
module.exports = {
    darkMode: ["class"],
    content: [
        './pages/**/*.{ts,tsx}',
        './components/**/*.{ts,tsx}',
        './app/**/*.{ts,tsx}',
        './src/**/*.{ts,tsx}',
    ],
    theme: {
        container: {
            center: true,
            padding: "2rem",
            screens: {
                "2xl": "1400px",
            },
        },
        extend: {
            colors: {
                border: "hsl(var(--border))",
                input: "hsl(var(--input))",
                ring: "hsl(var(--ring))",
                background: "hsl(var(--background))",
                foreground: "hsl(var(--foreground))",
                primary: {
                    DEFAULT: "hsl(var(--primary))",
                    foreground: "hsl(var(--primary-foreground))",
                },
                secondary: {
                    DEFAULT: "hsl(var(--secondary))",
                    foreground: "hsl(var(--secondary-foreground))",
                },
                destructive: {
                    DEFAULT: "hsl(var(--destructive))",
                    foreground: "hsl(var(--destructive-foreground))",
                },
                muted: {
                    DEFAULT: "hsl(var(--muted))",
                    foreground: "hsl(var(--muted-foreground))",
                },
                accent: {
                    DEFAULT: "hsl(var(--accent))",
                    foreground: "hsl(var(--accent-foreground))",
                },
                popover: {
                    DEFAULT: "hsl(var(--popover))",
                    foreground: "hsl(var(--popover-foreground))",
                },
                card: {
                    DEFAULT: "hsl(var(--card))",
                    foreground: "hsl(var(--card-foreground))",
                },
                // --- CUSTOM THEME OVERRIDES ---
                slate: {
                    50: '#fafaf9',  // stone-50
                    100: '#f5f5f4', // stone-100
                    200: '#e7e5e4', // stone-200
                    300: '#d6d3d1', // stone-300
                    400: '#a8a29e', // stone-400
                    500: '#78716c', // stone-500
                    600: '#57534e', // stone-600
                    700: '#44403c', // stone-700
                    800: '#292524', // stone-800
                    900: '#1c1917', // stone-900 (deep earth)
                },
                blue: {
                    50: '#ecfdf5',  // emerald-50
                    100: '#d1fae5', // emerald-100
                    200: '#a7f3d0', // emerald-200
                    300: '#6ee7b7', // emerald-300
                    400: '#34d399', // emerald-400
                    500: '#10b981', // emerald-500
                    600: '#059669', // emerald-600 (vibrant green)
                    700: '#047857', // emerald-700
                    800: '#065f46', // emerald-800
                    900: '#064e3b', // emerald-900
                },
                indigo: {
                    50: '#fffbeb',  // amber-50
                    100: '#fef3c7', // amber-100
                    200: '#fde68a', // amber-200
                    300: '#fcd34d', // amber-300
                    400: '#fbbf24', // amber-400
                    500: '#f59e0b', // amber-500
                    600: '#d97706', // amber-600 (warm orange/gold)
                    700: '#b45309', // amber-700
                    800: '#92400e', // amber-800
                    900: '#3a1602ff', // amber-900
                }
            },
            borderRadius: {
                lg: "var(--radius)",
                md: "calc(var(--radius) - 2px)",
                sm: "calc(var(--radius) - 4px)",
            },
            keyframes: {
                "accordion-down": {
                    from: { height: "0" },
                    to: { height: "var(--radix-accordion-content-height)" },
                },
                "accordion-up": {
                    from: { height: "var(--radix-accordion-content-height)" },
                    to: { height: "0" },
                },
            },
            animation: {
                "accordion-down": "accordion-down 0.2s ease-out",
                "accordion-up": "accordion-up 0.2s ease-out",
            },
        },
    },
    plugins: [require("tailwindcss-animate")],
}
