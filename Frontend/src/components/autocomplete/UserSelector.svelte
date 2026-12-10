<script>
    import { get } from '../../lib/api.svelte';
    import AutoComplete from './Input.svelte';

	let { commit = defaultCommit, input_id = null, user = $bindable(null) } = $props();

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
</script>

<AutoComplete {commit} {getProposals} {display} {input_id} bind:value={user} />

<!--<pre style="text-align: left">User:<code>{JSON.stringify(user, null, 2)}</code></pre><!-- -->