<script lang="ts">
  import { page } from '$app/stores';
  import '../app.css';
  import favicon from '$lib/assets/favicon.svg';
  
  let { children } = $props();
</script>

<svelte:head>
  <link rel="icon" href={favicon} />
</svelte:head>

<div class="min-h-screen bg-gray-100">
  <!-- Navigation -->
  <nav class="bg-white shadow-sm border-b">
    <div class="max-w-6xl mx-auto px-4 py-4">
      <div class="flex justify-between items-center">
        <h1 class="text-xl font-bold text-gray-900">
          Company Ranker
        </h1>
        
        <div class="flex space-x-6">
          <a 
            href="/" 
            class="text-gray-600 hover:text-gray-900 font-medium transition-colors
                   {$page.url.pathname === '/' ? 'text-blue-600 border-b-2 border-blue-600 pb-1' : ''}"
          >
            Compare
          </a>
          <a 
            href="/leaderboard" 
            class="text-gray-600 hover:text-gray-900 font-medium transition-colors
                   {$page.url.pathname === '/leaderboard' ? 'text-blue-600 border-b-2 border-blue-600 pb-1' : ''}"
          >
            Leaderboard
          </a>
        </div>
      </div>
    </div>
  </nav>

  <!-- Page Content -->
  {@render children?.()}
</div>