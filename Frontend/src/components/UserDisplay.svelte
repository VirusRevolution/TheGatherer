<script>
    import { getUser } from '../lib/user.svelte';
    let { id } = $props();

    let userPromise = getUser(id);
</script>

{#await userPromise}
<span>loading user data…</span>
{:then user}
<span>{user.name} ({user.email})</span>
{:catch error}
<span class="error">Could not load user: {error.message}</span>
{/await}