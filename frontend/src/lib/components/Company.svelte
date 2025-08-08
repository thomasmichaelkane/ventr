<script lang="ts">
  import type { Company } from '$lib/types.js';

  let { 
    company,
    isSelected = false,
    onSelect,
  }: {
    company: Company;
    isSelected?: boolean;
    onSelect: (company: Company) => void;
    disabled?: boolean;
  } = $props();

  function handleClick() {
    onSelect(company);
  }


</script>

<button
  class="
    w-full max-w-sm p-6 bg-white rounded-lg shadow-md border-2 border-gray-200
    transition-all duration-300 ease-in-out cursor-pointer
    hover:bg-gray-50 hover:shadow-lg hover:border-gray-300 hover:-translate-y-1
    focus:outline-none focus:ring-4 focus:ring-blue-300
    {isSelected ? 'bg-gradient-to-br from-yellow-100 to-amber-100 shadow-lg' : ''}
  "
  onclick={handleClick}
>
  <!-- Logo -->
  <div class="flex justify-center mb-4">
    <img 
      src={company.logo} 
      alt="{company.name} logo"
      class="w-16 h-16 object-cover rounded-lg shadow-sm"
    />
  </div>
  
  <!-- Company Name -->
  <h3 class="text-xl font-semibold text-gray-900 mb-3 text-center">
    {company.name}
  </h3>
  
  <!-- Description -->
  <p class="text-gray-600 text-center leading-relaxed">
    {company.description}
  </p>
</button>