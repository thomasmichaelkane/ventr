<script lang="ts">
	import type { Company } from '$lib/types.js';
	import { generateLogoUrl } from '$lib/utils/logo.js';
	import { api } from '$lib/api.js';

	interface RankedCompany extends Company {
		rank: number;
	}

	// State management
	let companies = $state<RankedCompany[]>([]);
	let loading = $state(false);
	let error = $state<string | null>(null);
	let lastUpdated = $state<Date | null>(null);

	// Load leaderboard data
	async function loadLeaderboard() {
		loading = true;
		error = null;

		try {
			const leaderboardData = await api.getLeaderboard();
			
			// Transform and add rank numbers
			companies = leaderboardData.map((company, index) => ({
				...company,
				rank: index + 1,
				logo: generateLogoUrl(company.name, company.id)
			}));
			
			lastUpdated = new Date();
		} catch (err) {
			error = err instanceof Error ? err.message : 'Failed to load leaderboard';
			console.error('Error loading leaderboard:', err);
		}

		loading = false;
	}

	// Auto-refresh functionality
	let refreshInterval: number;
	
	function startAutoRefresh() {
		// Refresh every 30 seconds
		refreshInterval = setInterval(loadLeaderboard, 30000);
	}

	function stopAutoRefresh() {
		if (refreshInterval) {
			clearInterval(refreshInterval);
		}
	}

	// Load initial data and start auto-refresh
	$effect(() => {
		loadLeaderboard();
		startAutoRefresh();

		// Cleanup on component destruction
		return () => {
			stopAutoRefresh();
		};
	});

	// Helper to format the last updated time
	function formatLastUpdated(): string {
		if (!lastUpdated) return '';
		
		const now = new Date();
		const diffMs = now.getTime() - lastUpdated.getTime();
		const diffSeconds = Math.floor(diffMs / 1000);
		const diffMinutes = Math.floor(diffSeconds / 60);

		if (diffSeconds < 60) {
			return `Updated ${diffSeconds}s ago`;
		} else if (diffMinutes < 60) {
			return `Updated ${diffMinutes}m ago`;
		} else {
			return `Updated at ${lastUpdated.toLocaleTimeString()}`;
		}
	}
</script>

<svelte:head>
  <title>Company Leaderboard - Company Ranker</title>
</svelte:head>

<main class="py-8 px-4">
	<div class="max-w-4xl mx-auto">
		<!-- Header -->
		<div class="text-center mb-8">
			<h1 class="text-3xl font-bold text-gray-900 mb-2">
				Company Leaderboard
			</h1>
			<p class="text-gray-600">
				Companies ranked by ELO rating based on user preferences
			</p>
			
			<!-- Refresh Button -->
			<div class="mt-4">
				<button
					onclick={loadLeaderboard}
					disabled={loading}
					class="
						px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700
						focus:outline-none focus:ring-4 focus:ring-blue-300
						transition-colors disabled:opacity-50 disabled:cursor-not-allowed
						text-sm
					"
				>
					{#if loading}
						<div class="flex items-center">
							<div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
							Refreshing...
						</div>
					{:else}
						🔄 Refresh
					{/if}
				</button>
			</div>
		</div>

		<!-- Loading State -->
		{#if loading && companies.length === 0}
			<div class="flex justify-center items-center min-h-[400px]">
				<div class="text-center">
					<div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
					<p class="text-gray-600">Loading leaderboard...</p>
				</div>
			</div>
		{:else if error && companies.length === 0}
			<!-- Error State -->
			<div class="flex justify-center items-center min-h-[400px]">
				<div class="text-center">
					<div class="text-red-500 mb-4">
						<svg class="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
						</svg>
					</div>
					<h2 class="text-xl font-semibold text-gray-900 mb-2">Failed to load leaderboard</h2>
					<p class="text-gray-600 mb-4">{error}</p>
					<button
						onclick={loadLeaderboard}
						class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
					>
						Try Again
					</button>
				</div>
			</div>
		{:else if companies.length === 0}
			<!-- Empty State -->
			<div class="flex justify-center items-center min-h-[400px]">
				<div class="text-center">
					<p class="text-gray-600 mb-4">No companies found</p>
					<button
						onclick={loadLeaderboard}
						class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
					>
						Refresh
					</button>
				</div>
			</div>
		{:else}
			<!-- Leaderboard -->
			<div class="bg-white rounded-lg shadow-md overflow-hidden">
				{#each companies as company, index}
					<div
						class="
							flex items-center p-4 border-b border-gray-100 last:border-b-0
							hover:bg-gray-50 transition-colors
							{index === 0 ? 'bg-gradient-to-r from-yellow-50 to-amber-50 py-6' : ''}
						"
					>
						<!-- Rank -->
						<div class="flex-shrink-0 w-16 text-center">
              <span class="text-lg font-semibold text-gray-600">#{company.rank}</span>
						</div>

						<!-- Logo -->
						<div class="flex-shrink-0 mx-4">
							<img
								src={company.logo}
								alt="{company.name} logo"
								class="
									rounded-lg object-cover shadow-sm
									{index === 0 ? 'w-16 h-16' : 'w-12 h-12'}
								"
							/>
						</div>

						<!-- Company Info -->
						<div class="flex-grow min-w-0">
							<h3 class="
								font-semibold text-gray-900 truncate
								{index === 0 ? 'text-2xl' : 'text-lg'}
							">
								{company.name}
							</h3>
              <p class="text-gray-600 text-sm truncate mt-1">
                {company.description}
              </p>
						</div>

						<!-- Stats -->
						<div class="flex-shrink-0 text-right">
							<div class="
								font-bold
								{index === 0 ? 'text-2xl text-yellow-600' : `text-xl`}
							">
								{Math.round(company.elo_rating)}
							</div>
						</div>
					</div>
				{/each}
			</div>

			<!-- Stats Footer -->
			<div class="mt-6 text-center text-gray-500 text-sm space-y-1">
				<div>Showing {companies.length} companies</div>
				{#if lastUpdated}
					<div>{formatLastUpdated()}</div>
				{/if}
				{#if error}
					<div class="text-red-500">⚠️ {error}</div>
				{/if}
			</div>
		{/if}
	</div>
</main>