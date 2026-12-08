/*--------------------------------------------------------------------------------------------------
| This file is distributed under the MIT License.
| See accompanying file /LICENSE for details.
*-------------------------------------------------------------------------------------------------*/
#pragma once

#include <set>
#include <utility>
#include <functional>
#include <cstdint>

// MAPSIM README patch: hash_combine moved from namespace std into bill, so it
// no longer collides with Boost's hash_combine.
namespace bill {

template<class T>
inline void hash_combine(std::size_t& seed, T const& v)
{
    seed ^= std::hash<T>()(v) + 0x9e3779b9 + (seed << 6) + (seed >> 2);
}

} // namespace bill

namespace std {

template<typename T>
struct hash<std::set<T>> {
    using argument_type = std::set<T>;
    using result_type = size_t;
    result_type operator()(argument_type const& in) const
    {
        result_type seed = 0;
        for (auto& element : in) {
            bill::hash_combine(seed, element);
        }
        return seed;
    }
};

template<>
struct hash<std::pair<uint32_t, uint32_t>> {
    using argument_type = std::pair<uint32_t, uint32_t>;
    using result_type = size_t;
    result_type operator()(argument_type const& in) const
    {
        result_type seed = 0;
        bill::hash_combine(seed, in.first);
        bill::hash_combine(seed, in.second);
        return seed;
    }
};

} // namespace std
