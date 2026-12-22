<script>
    import { get } from '../../lib/api.svelte';
    import AutoComplete from './Input.svelte';

	let { commit = defaultCommit, user = $bindable(), user_id = $bindable() } = $props();

    function defaultCommit(user){
    }

    function display(user){
        return `${user.name} (${user.id})`;
    }

    async function getProposals(key){
        const resp = await get('user/find/'+key);
        if (resp.ok){
            return await resp.json();
        }
    }

    function updateUserId(){
        if (user) user_id = user.id;
    }

    $effect(updateUserId);
</script>

<AutoComplete {commit} {getProposals} {display} bind:value={user} />

<!--<pre style="text-align: left">User:<code>{JSON.stringify(user, null, 2)}</code></pre><!-- -->