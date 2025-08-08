<script lang="ts">
	import Company from '$lib/components/Company.svelte';
	import { generateLogoUrl } from '$lib/utils/logo.js';
	import type { Company as CompanyType, CompanyPair } from '$lib/types.js';
	import { api, voting } from '$lib/api.js';

	// State management
	let companyPair = $state<CompanyPair | null>(null);
	let selectedCompany = $state<CompanyType | null>(null);
	let loading = $state(false);
	let error = $state<string | null>(null);
	let submittingVote = $state(false);

	// Load initial company pair
	async function loadCompanyPair() {
		loading = true;
		error = null;
		selectedCompany = null;
		
		try {
			companyPair = await api.getCompanyPair();
		} catch (err) {
			error = err instanceof Error ? err.message : 'Failed to load companies';
			console.error('Error loading company pair:', err);
		}
		
		loading = false;
	}

	// Handle company selection
	function handleCompanySelect(company: CompanyType) {
		selectedCompany = company;
	}

	// Handle vote confirmation
	async function handleConfirm() {
		if (!selectedCompany || !companyPair || submittingVote) return;

		submittingVote = true;
		error = null;

		// Determine winner and loser
		const winnerId = selectedCompany.id;
		const loserId = selectedCompany.id === companyPair.company_a.id 
			? companyPair.company_b.id 
			: companyPair.company_a.id;

		try {
			// Submit vote and get next pair in one go
			const result = await voting.voteAndGetNext(winnerId, loserId);
			
			console.log('Vote submitted:', result.voteResult);
			
			// Update with new pair
			companyPair = result.nextPair;
			selectedCompany = null;
			
		} catch (err) {
			error = err instanceof Error ? err.message : 'Failed to submit vote';
			console.error('Error submitting vote:', err);
		}
		
		submittingVote = false;
	}

	// Load initial data when component mounts
	$effect(() => {
		loadCompanyPair();
	});

	// Helper to get company logo (fallback to generated if no logo_url)
	function getCompanyLogo(company: CompanyType): string {
		return generateLogoUrl(company.name, company.id);
	}

	// Transform API company data to match your component expectations
	function transformCompany(company: CompanyType): CompanyType {
		return {
			...company,
			logo: getCompanyLogo(company)
		};
	}
</script>

<svelte:head>
	<title>Company Comparison</title>
</svelte:head>

<main class="min-h-screen bg-gray-100 py-12 px-4">
	<div class="max-w-6xl mx-auto">
		<!-- Header -->
		<div class="text-center mb-12">
			<h1 class="text-4xl font-bold text-gray-900 mb-4">
				Choose Your Preferred Company
			</h1>
			<p class="text-lg text-gray-600">
				Select the company you prefer from the two options below
			</p>
		</div>

		<!-- Loading State -->
		{#if loading}
			<div class="flex justify-center items-center min-h-[400px]">
				<div class="text-center">
					<div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
					<p class="text-gray-600">Loading companies...</p>
				</div>
			</div>
		{:else if error}
			<!-- Error State -->
			<div class="flex justify-center items-center min-h-[400px]">
				<div class="text-center">
					<div class="text-red-500 mb-4">
						<svg class="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
						</svg>
					</div>
					<h2 class="text-xl font-semibold text-gray-900 mb-2">Oops! Something went wrong</h2>
					<p class="text-gray-600 mb-4">{error}</p>
					<button
						onclick={loadCompanyPair}
						class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
					>
						Try Again
					</button>
				</div>
			</div>
		{:else if companyPair}
			<!-- Company Comparison -->
			<div class="flex flex-col lg:flex-row gap-8 justify-center items-center lg:items-stretch mb-8">
				<Company
					company={transformCompany(companyPair.company_a)}
					isSelected={selectedCompany?.id === companyPair.company_a.id}
					onSelect={handleCompanySelect}
					disabled={submittingVote}
				/>
				
				<div class="flex items-center">
					<div class="text-2xl font-bold text-gray-400">VS</div>
				</div>
				
				<Company
					company={transformCompany(companyPair.company_b)}
					isSelected={selectedCompany?.id === companyPair.company_b.id}
					onSelect={handleCompanySelect}
					disabled={submittingVote}
				/>
			</div>

			<!-- Confirm Button (appears when selection made) -->
			{#if selectedCompany}
				<div class="flex justify-center">
					<button
						class="
							px-8 py-3 bg-blue-600 text-white font-semibold rounded-lg
							hover:bg-blue-700 focus:outline-none focus:ring-4 focus:ring-blue-300
							transition-colors duration-200 shadow-md hover:shadow-lg
							disabled:opacity-50 disabled:cursor-not-allowed
						"
						onclick={handleConfirm}
						disabled={submittingVote}
					>
						{#if submittingVote}
							<div class="flex items-center">
								<div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
								Submitting...
							</div>
						{:else}
							Confirm Selection: {selectedCompany.name}
						{/if}
					</button>
				</div>
			{/if}

			<!-- Vote Success Feedback -->
			{#if submittingVote}
				<div class="text-center mt-4">
					<p class="text-gray-600">Recording your vote...</p>
				</div>
			{/if}
		{:else}
			<!-- Empty State (shouldn't happen, but good fallback) -->
			<div class="flex justify-center items-center min-h-[400px]">
				<div class="text-center">
					<p class="text-gray-600 mb-4">No companies available for comparison</p>
					<button
						onclick={loadCompanyPair}
						class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
					>
						Refresh
					</button>
				</div>
			</div>
		{/if}
	</div>
</main>