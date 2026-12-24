<script>
    import { getUser } from '../lib/user.svelte';
    let { id } = $props();

    let userPromise = $derived(getUser(id));
</script>

{#await userPromise}
<span>id</span>
{:then user}
<span>{user.name} ({user.id})</span>
{:catch error}
<span class="error">Could not load user: {error.message}</span>
{/await}